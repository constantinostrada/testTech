"""
Tests for the GET /api/v1/version endpoint.
"""

import sys

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_version_returns_200(client: AsyncClient) -> None:
    response = await client.get("/api/v1/version")
    assert response.status_code == 200


@pytest.mark.asyncio
async def test_version_response_fields(client: AsyncClient) -> None:
    response = await client.get("/api/v1/version")
    data = response.json()

    assert "version" in data
    assert "name" in data
    assert "node_version" in data


@pytest.mark.asyncio
async def test_version_values(client: AsyncClient) -> None:
    response = await client.get("/api/v1/version")
    data = response.json()

    # name and version must be non-empty strings read from pyproject.toml
    assert isinstance(data["version"], str) and data["version"]
    assert isinstance(data["name"], str) and data["name"]

    # node_version must reflect the current Python runtime
    expected_python = (
        f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}"
    )
    assert data["node_version"] == expected_python


@pytest.mark.asyncio
async def test_version_name_matches_pyproject(client: AsyncClient) -> None:
    response = await client.get("/api/v1/version")
    data = response.json()
    assert data["name"] == "techstack-backend"


@pytest.mark.asyncio
async def test_version_no_extra_fields(client: AsyncClient) -> None:
    response = await client.get("/api/v1/version")
    data = response.json()
    assert set(data.keys()) == {"version", "name", "node_version"}
