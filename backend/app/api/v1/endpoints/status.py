"""
Status endpoint — reports the operational state of the API and its dependencies.
"""

from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.config import settings
from app.schemas.status import DatabaseStatus, ServiceStatus

router = APIRouter()


@router.get(
    "",
    response_model=ServiceStatus,
    summary="Retrieve API and dependency status",
)
async def get_status(
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ServiceStatus:
    """
    Return the current operational status of the API together with a
    connectivity check for each external dependency (database).

    - **status**: `"ok"` when all dependencies are reachable, `"degraded"` otherwise.
    - **version**: running application version.
    - **environment**: active deployment environment.
    - **database**: result of a lightweight connectivity probe.
    """
    db_reachable = await _check_database(db)

    overall = "ok" if db_reachable else "degraded"

    return ServiceStatus(
        status=overall,
        version=settings.VERSION,
        environment=settings.ENVIRONMENT,
        database=DatabaseStatus(reachable=db_reachable),
    )


# =============================================================================
# Internal helpers
# =============================================================================

async def _check_database(db: AsyncSession) -> bool:
    """Probe the database with a minimal query; return False on any error."""
    try:
        await db.execute(text("SELECT 1"))
        return True
    except Exception:
        return False
