"""
Request logging middleware — logs method, path, status code, and response time
for every HTTP request processed by the application.
"""

import logging
import time
import uuid

from starlette.requests import Request
from starlette.types import ASGIApp, Message, Receive, Scope, Send

logger = logging.getLogger(__name__)


class RequestLoggingMiddleware:
    """Pure-ASGI middleware that emits a structured INFO log line for every request.

    Implemented as a raw ASGI middleware (rather than ``BaseHTTPMiddleware``) so
    that it sits *outside* Starlette's exception handler layer and therefore
    always observes the final HTTP status code — even when an endpoint raises an
    unhandled exception that gets converted to a 500 response.

    Each log record includes:
    - ``request_id`` — a per-request UUID for end-to-end traceability.
    - ``method``     — HTTP verb (GET, POST, …).
    - ``path``       — URL path (query string excluded to avoid leaking PII).
    - ``status_code``— HTTP response status code.
    - ``duration_ms``— wall-clock response time in milliseconds.
    """

    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        request = Request(scope)
        request_id = str(uuid.uuid4())
        start_time = time.perf_counter()
        status_code = 500

        async def send_with_capture(message: Message) -> None:
            nonlocal status_code
            if message["type"] == "http.response.start":
                status_code = message["status"]
                # Inject the request ID header before headers are sent.
                headers = list(message.get("headers", []))
                headers.append(
                    (b"x-request-id", request_id.encode())
                )
                message = {**message, "headers": headers}
            await send(message)

        try:
            await self.app(scope, receive, send_with_capture)
        finally:
            duration_ms = round((time.perf_counter() - start_time) * 1000, 2)
            logger.info(
                "request completed",
                extra={
                    "request_id": request_id,
                    "method": request.method,
                    "path": request.url.path,
                    "status_code": status_code,
                    "duration_ms": duration_ms,
                },
            )
