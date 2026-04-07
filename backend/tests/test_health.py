"""
Health-check endpoint tests.

Verifies both the HTTP response contract and the structured log record
emitted on every request (timestamp, response_time_ms, status, endpoint).
"""

import json
import logging

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_health_check_response(client: AsyncClient) -> None:
    """Health endpoint returns 200 with expected JSON body."""
    response = await client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert "version" in data


@pytest.mark.asyncio
async def test_health_check_structured_log(client: AsyncClient, caplog: pytest.LogCaptureFixture) -> None:
    """Health endpoint emits one structured log record with required fields."""
    with caplog.at_level(logging.INFO, logger="app.main"):
        await client.get("/health")

    # Exactly one INFO record should be emitted by the health handler.
    health_records = [r for r in caplog.records if r.getMessage() == "health check"]
    assert len(health_records) == 1, "Expected exactly one 'health check' log record"

    record = health_records[0]

    # Required structured fields
    assert record.levelname == "INFO"
    assert record.endpoint == "/health"
    assert record.status == "ok"
    assert isinstance(record.response_time_ms, float)
    assert record.response_time_ms >= 0

    # Query parameters must never appear in log records.
    assert not hasattr(record, "query_string"), "Query parameters must not be logged"


@pytest.mark.asyncio
async def test_health_check_log_excludes_query_params(client: AsyncClient, caplog: pytest.LogCaptureFixture) -> None:
    """Query parameters sent to the health endpoint are never logged."""
    with caplog.at_level(logging.INFO, logger="app.main"):
        await client.get("/health?token=supersecret&debug=true")

    health_records = [r for r in caplog.records if r.getMessage() == "health check"]
    assert len(health_records) == 1

    record = health_records[0]
    record_dict = record.__dict__

    # Neither the key names nor the values should appear in the log record.
    for sensitive_value in ("supersecret", "token", "debug", "true"):
        assert sensitive_value not in str(record_dict), (
            f"Query param value '{sensitive_value}' must not appear in the log record"
        )


@pytest.mark.asyncio
async def test_health_check_log_is_valid_json(client: AsyncClient, capsys: pytest.CaptureFixture) -> None:
    """The JSON formatter produces valid, parseable JSON for health check logs."""
    await client.get("/health")

    captured = capsys.readouterr()
    # Each non-empty line emitted to stdout must be valid JSON.
    log_lines = [line for line in captured.out.splitlines() if line.strip()]
    assert log_lines, "Expected at least one JSON log line on stdout"

    for line in log_lines:
        parsed = json.loads(line)  # raises if invalid JSON
        # Every log line must carry the mandatory envelope fields.
        assert "timestamp" in parsed
        assert "level" in parsed
        assert "message" in parsed

    # At least one line should be the health check record.
    health_lines = [json.loads(l) for l in log_lines if json.loads(l).get("message") == "health check"]
    assert len(health_lines) == 1

    health_log = health_lines[0]
    assert health_log["endpoint"] == "/health"
    assert health_log["status"] == "ok"
    assert isinstance(health_log["response_time_ms"], float)
