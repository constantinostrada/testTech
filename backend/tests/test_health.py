"""
Health-check endpoint tests — GET /api/v1/health
"""

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_health_check_status_code(client: AsyncClient) -> None:
    response = await client.get("/api/v1/health")
    assert response.status_code == 200


@pytest.mark.asyncio
async def test_health_check_payload(client: AsyncClient) -> None:
    response = await client.get("/api/v1/health")
    data = response.json()

    assert data["status"] == "ok"
    assert isinstance(data["uptime"], float)
    assert data["uptime"] >= 0
    assert "timestamp" in data
    # timestamp must be a valid ISO-8601 string
    from datetime import datetime
    parsed = datetime.fromisoformat(data["timestamp"])
    assert parsed.tzinfo is not None, "timestamp must be timezone-aware"
