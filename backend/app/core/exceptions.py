"""Consistent, non-sensitive HTTP error responses."""

from __future__ import annotations

import logging
from collections.abc import Mapping
from typing import Any, cast

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.core.request_context import get_request_id, is_valid_request_id

logger = logging.getLogger(__name__)
_STATUS_MESSAGES = {
    400: "The request could not be processed.",
    401: "Authentication is required.",
    403: "The requested action is not permitted.",
    404: "The requested resource was not found.",
    405: "The requested method is not allowed.",
    409: "The request conflicts with the current resource state.",
    429: "Too many requests. Try again later.",
    503: "The service is temporarily unavailable.",
}


def _get_request_id(request: Request) -> str | None:
    """Read the canonical ID from request state, then fall back to context."""
    state_request_id = getattr(request.state, "request_id", None)
    if isinstance(state_request_id, str) and is_valid_request_id(state_request_id):
        return state_request_id

    context_request_id = get_request_id()
    if isinstance(context_request_id, str) and is_valid_request_id(context_request_id):
        return context_request_id

    return None


def _error_response(
    request: Request,
    *,
    status_code: int,
    code: str,
    message: str,
    details: Any = None,
    headers: Mapping[str, str] | None = None,
) -> JSONResponse:
    request_id = _get_request_id(request)
    error: dict[str, Any] = {
        "code": code,
        "message": message,
        "request_id": request_id,
    }
    if details is not None:
        error["details"] = details

    response_headers = {
        key: value
        for key, value in (headers or {}).items()
        if key.lower() != "x-request-id"
    }
    if request_id is not None:
        response_headers["X-Request-ID"] = request_id

    return JSONResponse(
        status_code=status_code,
        content={"error": error},
        headers=response_headers,
    )


async def http_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """Map HTTP exceptions to a stable error contract without echoing details."""
    exc = cast(StarletteHTTPException, exc)
    detail = exc.detail
    if isinstance(detail, Mapping):
        code = detail.get("code")
        message = detail.get("message")
        if isinstance(code, str) and isinstance(message, str):
            return _error_response(
                request,
                status_code=exc.status_code,
                code=code,
                message=message,
                headers=exc.headers,
            )

    status_code = exc.status_code
    message = _STATUS_MESSAGES.get(status_code, "The request could not be completed.")
    return _error_response(
        request,
        status_code=status_code,
        code=f"HTTP_{status_code}",
        message=message,
        headers=exc.headers,
    )


async def validation_exception_handler(
    request: Request,
    exc: Exception,
) -> JSONResponse:
    """Return field locations and error types, never submitted input values."""
    exc = cast(RequestValidationError, exc)
    details = []
    for error in exc.errors():
        location = ".".join(str(part)[:64] for part in error.get("loc", ()))
        details.append({"field": location, "reason": str(error.get("type", "invalid"))[:64]})
    return _error_response(
        request,
        status_code=422,
        code="VALIDATION_ERROR",
        message="Request validation failed.",
        details=details,
    )


async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """Log only safe exception metadata and return a generic server error."""
    request_id = _get_request_id(request)
    extra: dict[str, Any] = {
        "event_name": "unhandled_application_exception",
        "exception_type": type(exc).__name__,
        "http_path": request.url.path,
    }
    if request_id is not None:
        extra["request_id"] = request_id

    logger.error(
        "unhandled_application_exception",
        extra=extra,
    )
    return _error_response(
        request,
        status_code=500,
        code="INTERNAL_ERROR",
        message="An unexpected server error occurred.",
    )


def register_exception_handlers(app: FastAPI) -> None:
    """Register the application-wide safe error handlers."""
    app.add_exception_handler(StarletteHTTPException, http_exception_handler)
    app.add_exception_handler(RequestValidationError, validation_exception_handler)
    app.add_exception_handler(Exception, unhandled_exception_handler)
