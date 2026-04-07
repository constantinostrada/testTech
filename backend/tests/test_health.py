"""
Tests for the GET /health endpoint.

Covers:
- Basic response (no query params)
- verbose=false  (explicit falsy value)
- verbose=true   (system info included)
- verbose=<invalid> (422 returned)
"""

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_health_check_default(client: AsyncClient) -> None:
    """Default health check returns status and version, no system info."""
    response = await client.get("/health")

    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert "version" in data
    assert "system" not in data


@pytest.mark.asyncio
async def test_health_check_verbose_false(client: AsyncClient) -> None:
    """Explicit verbose=false behaves identically to the default."""
    response = await client.get("/health", params={"verbose": "false"})

    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert "version" in data
    assert "system" not in data


@pytest.mark.asyncio
async def test_health_check_verbose_true(client: AsyncClient) -> None:
    """verbose=true adds a system block with environment, python_version and platform."""
    response = await client.get("/health", params={"verbose": "true"})

    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert "version" in data

    system = data.get("system")
    assert system is not None, "Expected 'system' key in verbose response"
    assert "environment" in system
    assert "python_version" in system
    assert "platform" in system


@pytest.mark.asyncio
async def test_health_check_verbose_invalid(client: AsyncClient) -> None:
    """A non-boolean value for verbose must return 422 Unprocessable Entity."""
    response = await client.get("/health", params={"verbose": "yes"})

    assert response.status_code == 422


@pytest.mark.asyncio
async def test_health_check_verbose_invalid_numeric(client: AsyncClient) -> None:
    """A numeric-string that is not 0/1 must return 422 Unprocessable Entity."""
    response = await client.get("/health", params={"verbose": "2"})

    assert response.status_code == 422
