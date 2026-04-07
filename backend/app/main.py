"""
TechStack — FastAPI Application Entry Point
"""

import time
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import JSONResponse

from app.api.v1.router import api_router
from app.core.config import settings
from app.core.database import engine, Base
from app.core.logging import configure_logging, get_logger

logger = get_logger(__name__)


# =============================================================================
# Lifespan — startup / shutdown events
# =============================================================================
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Handle application startup and shutdown."""
    configure_logging()
    # Startup
    async with engine.begin() as conn:
        # In production, use Alembic migrations instead of create_all
        if settings.ENVIRONMENT == "development":
            await conn.run_sync(Base.metadata.create_all)
    yield
    # Shutdown
    await engine.dispose()


# =============================================================================
# App factory
# =============================================================================
def create_application() -> FastAPI:
    application = FastAPI(
        title=settings.PROJECT_NAME,
        version=settings.VERSION,
        description="TechStack API — powered by FastAPI & SageMaker",
        openapi_url=f"{settings.API_V1_STR}/openapi.json",
        docs_url=f"{settings.API_V1_STR}/docs" if settings.ENVIRONMENT != "production" else None,
        redoc_url=f"{settings.API_V1_STR}/redoc" if settings.ENVIRONMENT != "production" else None,
        lifespan=lifespan,
    )

    # ── Middleware ────────────────────────────────────────────────────────────
    application.add_middleware(
        CORSMiddleware,
        allow_origins=[str(origin) for origin in settings.BACKEND_CORS_ORIGINS],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    if settings.ENVIRONMENT == "production":
        application.add_middleware(
            TrustedHostMiddleware,
            allowed_hosts=settings.ALLOWED_HOSTS,
        )

    # ── Routers ───────────────────────────────────────────────────────────────
    application.include_router(api_router, prefix=settings.API_V1_STR)

    # ── Root health endpoint ──────────────────────────────────────────────────
    @application.get("/health", tags=["Health"])
    async def health_check(request: Request) -> JSONResponse:
        """Return service liveness status and log the request with timing."""
        start = time.monotonic()
        response_body = {"status": "ok", "version": settings.VERSION}
        response_time_ms = round((time.monotonic() - start) * 1000, 3)

        # Structured log — query parameters are intentionally excluded.
        logger.info(
            "health check",
            extra={
                "endpoint": request.url.path,
                "status": "ok",
                "response_time_ms": response_time_ms,
            },
        )

        return JSONResponse(response_body)

    return application


app = create_application()
