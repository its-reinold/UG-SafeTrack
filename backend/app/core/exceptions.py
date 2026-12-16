"""Consistent, non-sensitive HTTP error responses."""

from __future__ import annotations

import logging
from collections.abc import Mapping
from typing import Any, cast

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.core.request_context import get_request_id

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


def _error_response(
    request: Request,
    *,
    status_code: int,
    code: str,
    message: str,
    details: Any = None,
    headers: Mapping[str, str] | None = None,
) -> JSONResponse:
    error: dict[str, Any] = {
        "code": code,
        "message": message,
        "request_id": getattr(request.state, "request_id", None) or get_request_id(),
    }
    if details is not None:
        error["details"] = details
    return JSONResponse(
        status_code=status_code,
        content={"error": error},
        headers=dict(headers or {}),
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
    logger.error(
        "unhandled_application_exception",
        extra={
            "event_name": "unhandled_application_exception",
            "exception_type": type(exc).__name__,
            "http_path": request.url.path,
        },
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
