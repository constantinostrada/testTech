"""
Health-check endpoint — GET /api/v1/health

Returns the service status, process uptime (seconds), and current UTC timestamp.
"""

import time
from datetime import datetime, timezone

from fastapi import APIRouter

from app.schemas.health import HealthResponse

router = APIRouter()

# Record the moment the module is first imported (≈ process start).
_START_TIME: float = time.monotonic()


@router.get(
    "",
    response_model=HealthResponse,
    summary="Health check",
    description="Returns service status, process uptime in seconds, and the current UTC timestamp.",
)
async def health_check() -> HealthResponse:
    return HealthResponse(
        status="ok",
        uptime=round(time.monotonic() - _START_TIME, 3),
        timestamp=datetime.now(tz=timezone.utc),
    )
