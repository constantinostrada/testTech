"""
Tests for RequestLoggingMiddleware.

Verifies that every response:
- carries a valid ``X-Request-ID`` header.
- produces exactly one structured log record containing method, path,
  status_code, duration_ms, and request_id fields.
"""

import logging

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_response_contains_request_id_header(client: AsyncClient) -> None:
    """Each response must include a non-empty X-Request-ID header."""
    response = await client.get("/health")
    assert response.status_code == 200
    assert "x-request-id" in response.headers
    assert response.headers["x-request-id"] != ""


@pytest.mark.asyncio
async def test_request_id_is_unique_per_request(client: AsyncClient) -> None:
    """Every request must receive a distinct request ID."""
    r1 = await client.get("/health")
    r2 = await client.get("/health")
    assert r1.headers["x-request-id"] != r2.headers["x-request-id"]


@pytest.mark.asyncio
async def test_log_record_fields_on_success(
    client: AsyncClient, caplog: pytest.LogCaptureFixture
) -> None:
    """A successful request must produce a log record with all required fields."""
    with caplog.at_level(logging.INFO, logger="app.middleware.logging"):
        response = await client.get("/health")

    assert response.status_code == 200

    records = [r for r in caplog.records if r.name == "app.middleware.logging"]
    assert len(records) == 1, "Expected exactly one log record per request"

    record = records[0]
    assert record.getMessage() == "request completed"
    assert record.method == "GET"  # type: ignore[attr-defined]
    assert record.path == "/health"  # type: ignore[attr-defined]
    assert record.status_code == 200  # type: ignore[attr-defined]
    assert isinstance(record.duration_ms, float)  # type: ignore[attr-defined]
    assert record.duration_ms >= 0  # type: ignore[attr-defined]
    assert record.request_id == response.headers["x-request-id"]  # type: ignore[attr-defined]


@pytest.mark.asyncio
async def test_log_record_captures_correct_method_and_path(
    client: AsyncClient, caplog: pytest.LogCaptureFixture
) -> None:
    """The log record must reflect the actual HTTP method and path."""
    with caplog.at_level(logging.INFO, logger="app.middleware.logging"):
        response = await client.post(
            "/api/v1/auth/register",
            json={"email": "logger@example.com", "password": "secret123"},
        )

    records = [r for r in caplog.records if r.name == "app.middleware.logging"]
    assert len(records) == 1

    record = records[0]
    assert record.method == "POST"  # type: ignore[attr-defined]
    assert record.path == "/api/v1/auth/register"  # type: ignore[attr-defined]
    assert record.status_code == response.status_code  # type: ignore[attr-defined]


@pytest.mark.asyncio
async def test_log_record_on_not_found(
    client: AsyncClient, caplog: pytest.LogCaptureFixture
) -> None:
    """A 404 response must still produce a log record with the correct status code."""
    with caplog.at_level(logging.INFO, logger="app.middleware.logging"):
        response = await client.get("/does-not-exist")

    assert response.status_code == 404

    records = [r for r in caplog.records if r.name == "app.middleware.logging"]
    assert len(records) == 1
    assert records[0].status_code == 404  # type: ignore[attr-defined]
