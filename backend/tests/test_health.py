"""
Health-check endpoint tests.
"""

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_health_check(client: AsyncClient) -> None:
    response = await client.get("/health")

    assert response.status_code == 200

    data = response.json()
    assert data["status"] == "ok"
    assert isinstance(data["uptime"], float)
    assert data["uptime"] >= 0
    assert isinstance(data["timestamp"], int)
    assert data["timestamp"] > 0
    assert "version" in data
