"""
Metrics endpoint — exposes runtime and application-level statistics.
"""

import os
import time

import psutil
from fastapi import APIRouter
from fastapi.responses import JSONResponse

from app.core.config import settings

router = APIRouter()

# Record the moment the process started so we can compute uptime.
_PROCESS_START_TIME: float = time.time()


@router.get(
    "",
    summary="Application metrics",
    response_class=JSONResponse,
    tags=["Metrics"],
)
async def get_metrics() -> dict:
    """
    Return runtime metrics for the current application process.

    Includes:
    - **uptime_seconds** — seconds since the process started.
    - **cpu_percent** — process CPU utilisation (%).
    - **memory** — RSS and VMS memory usage in bytes.
    - **environment** — active deployment environment.
    - **version** — application version string.
    """
    process = psutil.Process(os.getpid())
    mem_info = process.memory_info()

    return {
        "data": {
            "uptime_seconds": round(time.time() - _PROCESS_START_TIME, 2),
            "cpu_percent": process.cpu_percent(interval=None),
            "memory": {
                "rss_bytes": mem_info.rss,
                "vms_bytes": mem_info.vms,
            },
            "environment": settings.ENVIRONMENT,
            "version": settings.VERSION,
        },
        "error": None,
        "status": "ok",
    }
