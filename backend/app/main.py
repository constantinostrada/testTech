"""
TechStack — FastAPI Application Entry Point
"""

import platform
import sys
from contextlib import asynccontextmanager
from typing import Annotated, Union

from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware

from app.api.v1.router import api_router
from app.core.config import settings
from app.core.database import engine, Base
from app.schemas.health import HealthResponse, HealthVerboseResponse, SystemInfo


# =============================================================================
# Lifespan — startup / shutdown events
# =============================================================================
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Handle application startup and shutdown."""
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
    @application.get(
        "/health",
        tags=["Health"],
        response_model=Union[HealthVerboseResponse, HealthResponse],
        summary="Health check",
        description=(
            "Returns the service status and version. "
            "Pass **?verbose=true** to include additional system information."
        ),
    )
    async def health_check(
        verbose: Annotated[
            bool,
            Query(description="Include system information in the response."),
        ] = False,
    ) -> Union[HealthVerboseResponse, HealthResponse]:
        base = HealthResponse(status="ok", version=settings.VERSION)

        if not verbose:
            return base

        return HealthVerboseResponse(
            **base.model_dump(),
            system=SystemInfo(
                environment=settings.ENVIRONMENT,
                python_version=sys.version,
                platform=platform.platform(),
            ),
        )

    return application


app = create_application()
