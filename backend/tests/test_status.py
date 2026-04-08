"""
Tests for the /api/v1/status endpoint.
"""

import pytest
from httpx import AsyncClient
from unittest.mock import AsyncMock, patch

from app.core.config import settings


STATUS_URL = f"{settings.API_V1_STR}/status"


@pytest.mark.asyncio
async def test_status_ok(client: AsyncClient) -> None:
    """All dependencies reachable → status is 'ok'."""
    response = await client.get(STATUS_URL)

    assert response.status_code == 200

    data = response.json()
    assert data["status"] == "ok"
    assert data["version"] == settings.VERSION
    assert data["environment"] == settings.ENVIRONMENT
    assert data["database"]["reachable"] is True


@pytest.mark.asyncio
async def test_status_degraded_when_db_unreachable(client: AsyncClient) -> None:
    """Database probe failure → status is 'degraded'."""
    with patch(
        "app.api.v1.endpoints.status._check_database",
        new=AsyncMock(return_value=False),
    ):
        response = await client.get(STATUS_URL)

    assert response.status_code == 200

    data = response.json()
    assert data["status"] == "degraded"
    assert data["database"]["reachable"] is False


@pytest.mark.asyncio
async def test_status_response_shape(client: AsyncClient) -> None:
    """Response always contains all required fields."""
    response = await client.get(STATUS_URL)
    data = response.json()

    assert {"status", "version", "environment", "database"} <= data.keys()
    assert {"reachable"} <= data["database"].keys()
