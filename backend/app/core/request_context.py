"""Correlation ID middleware and request-scoped context."""

from __future__ import annotations

import logging
import re
from contextvars import ContextVar, Token
from time import perf_counter
from uuid import uuid4

from starlette.types import ASGIApp, Message, Receive, Scope, Send

REQUEST_ID_HEADER = b"x-request-id"
_REQUEST_ID_PATTERN = re.compile(r"^[A-Za-z0-9._-]{1,128}$")
_request_id: ContextVar[str | None] = ContextVar("request_id", default=None)
logger = logging.getLogger(__name__)


def get_request_id() -> str | None:
    """Return the correlation ID for the current request context."""
    return _request_id.get()


def is_valid_request_id(value: str) -> bool:
    """Reject control characters and unbounded client-supplied IDs."""
    return bool(_REQUEST_ID_PATTERN.fullmatch(value))


def get_safe_route_path(scope: Scope) -> str:
    """Return the matched route template, never the raw client path."""
    route = scope.get("route")
    route_path = getattr(route, "path", None)
    return route_path if isinstance(route_path, str) else "[unmatched]"


class RequestContextMiddleware:
    """Attach a safe correlation ID and emit a minimal request log."""

    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        headers = dict(scope.get("headers", []))
        raw_request_id = headers.get(REQUEST_ID_HEADER, b"")
        try:
            candidate = raw_request_id.decode("ascii")
        except UnicodeDecodeError:
            candidate = ""
        request_id = candidate if is_valid_request_id(candidate) else uuid4().hex
        scope.setdefault("state", {})["request_id"] = request_id
        token: Token[str | None] = _request_id.set(request_id)
        started_at = perf_counter()
        status_code = 500

        async def send_with_request_id(message: Message) -> None:
            nonlocal status_code
            if message["type"] == "http.response.start":
                status_code = int(message["status"])
                response_headers = [
                    (key, value)
                    for key, value in message.get("headers", [])
                    if key.lower() != REQUEST_ID_HEADER
                ]
                response_headers.append((REQUEST_ID_HEADER, request_id.encode("ascii")))
                message = {**message, "headers": response_headers}
            await send(message)

        try:
            await self.app(scope, receive, send_with_request_id)
        finally:
            logger.info(
                "http_request_completed",
                extra={
                    "event_name": "http_request_completed",
                    "http_method": scope.get("method", ""),
                    "http_path": get_safe_route_path(scope),
                    "http_status": status_code,
                    "duration_ms": round((perf_counter() - started_at) * 1000, 2),
                },
            )
            _request_id.reset(token)
