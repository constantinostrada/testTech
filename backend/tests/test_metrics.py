"""
Tests for the /api/v1/metrics endpoint.
"""

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_metrics_returns_200(client: AsyncClient) -> None:
    response = await client.get("/api/v1/metrics")
    assert response.status_code == 200


@pytest.mark.asyncio
async def test_metrics_response_structure(client: AsyncClient) -> None:
    response = await client.get("/api/v1/metrics")
    body = response.json()

    assert body["status"] == "ok"
    assert body["error"] is None
    assert "data" in body


@pytest.mark.asyncio
async def test_metrics_data_fields(client: AsyncClient) -> None:
    response = await client.get("/api/v1/metrics")
    data = response.json()["data"]

    assert "uptime_seconds" in data
    assert isinstance(data["uptime_seconds"], float)
    assert data["uptime_seconds"] >= 0

    assert "cpu_percent" in data
    assert isinstance(data["cpu_percent"], float)

    assert "memory" in data
    assert "rss_bytes" in data["memory"]
    assert "vms_bytes" in data["memory"]
    assert data["memory"]["rss_bytes"] > 0

    assert "environment" in data
    assert "version" in data


@pytest.mark.asyncio
async def test_metrics_version_matches_config(client: AsyncClient) -> None:
    from app.core.config import settings

    response = await client.get("/api/v1/metrics")
    data = response.json()["data"]

    assert data["version"] == settings.VERSION
    assert data["environment"] == settings.ENVIRONMENT
