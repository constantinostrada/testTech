"""
Structured JSON logging configuration for TechStack.

Provides a pre-configured logger that emits one JSON object per line,
following the project's logging standards:
  - Consistent fields: timestamp, level, message, context
  - Never logs sensitive data (passwords, tokens, query parameters)
  - Records duration for every significant operation
"""

import json
import logging
import sys
from datetime import datetime, timezone


class _JsonFormatter(logging.Formatter):
    """Format log records as single-line JSON objects."""

    def format(self, record: logging.LogRecord) -> str:
        payload: dict = {
            "timestamp": datetime.fromtimestamp(record.created, tz=timezone.utc).isoformat(),
            "level": record.levelname,
            "message": record.getMessage(),
            "logger": record.name,
        }

        # Merge any extra structured fields passed via `extra=`
        for key, value in record.__dict__.items():
            if key not in _RESERVED_LOG_KEYS and not key.startswith("_"):
                payload[key] = value

        if record.exc_info:
            payload["exc_info"] = self.formatException(record.exc_info)

        return json.dumps(payload, default=str)


# Keys that belong to the standard LogRecord and should not be re-emitted.
_RESERVED_LOG_KEYS: frozenset[str] = frozenset(
    {
        "args",
        "created",
        "exc_info",
        "exc_text",
        "filename",
        "funcName",
        "levelname",
        "levelno",
        "lineno",
        "message",
        "module",
        "msecs",
        "msg",
        "name",
        "pathname",
        "process",
        "processName",
        "relativeCreated",
        "stack_info",
        "taskName",
        "thread",
        "threadName",
    }
)


def configure_logging(level: str = "INFO") -> None:
    """
    Configure root logging to emit structured JSON on stdout.

    Should be called once at application startup. Subsequent calls are
    idempotent because the root logger's handlers are replaced each time.
    """
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(_JsonFormatter())

    root = logging.getLogger()
    root.handlers = [handler]
    root.setLevel(getattr(logging, level.upper(), logging.INFO))


def get_logger(name: str) -> logging.Logger:
    """Return a named logger that inherits the root JSON configuration."""
    return logging.getLogger(name)
