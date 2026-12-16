"""Independent regression checks for platform request and log security."""

from __future__ import annotations

import asyncio
import json
import logging
import re

import httpx

from app.core.logging import JsonFormatter
from app.main import app


def test_json_formatter_redacts_secrets_from_message_and_extra_fields() -> None:
    logger = logging.getLogger("qa.platform.security")
    record = logger.makeRecord(
        name=logger.name,
        level=logging.ERROR,
        fn=__file__,
        lno=1,
        msg="request failed: Authorization: Bearer synthetic-bearer-secret",
        args=(),
        exc_info=None,
        extra={
            "database_url": "postgresql+psycopg://demo:synthetic-db-secret@db:5432/demo",
            "access_token": "synthetic-access-token",
        },
    )

    rendered = JsonFormatter().format(record)
    payload = json.loads(rendered)

    assert "synthetic-bearer-secret" not in rendered
    assert "synthetic-db-secret" not in rendered
    assert "synthetic-access-token" not in rendered
    assert payload["database_url"] == "[REDACTED]"
    assert payload["access_token"] == "[REDACTED]"


def test_invalid_oversized_request_id_is_replaced_at_http_boundary() -> None:
    from tests.api_client import request_api

    response = request_api(
        "GET",
        "/health",
        headers={"X-Request-ID": "r" * 129},
    )

    request_id = response.headers["x-request-id"]
    assert response.status_code == 200
    assert request_id != "r" * 129
    assert re.fullmatch(r"[A-Za-z0-9._-]{1,128}", request_id)


def test_concurrent_requests_keep_their_own_correlation_ids() -> None:
    async def send_requests() -> tuple[httpx.Response, httpx.Response]:
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(
            transport=transport,
            base_url="http://testserver",
        ) as client:
            first, second = await asyncio.gather(
                client.get("/health", headers={"X-Request-ID": "qa-request-a"}),
                client.get("/health", headers={"X-Request-ID": "qa-request-b"}),
            )
        return first, second

    first, second = asyncio.run(send_requests())

    assert first.status_code == 200
    assert second.status_code == 200
    assert first.headers["x-request-id"] == "qa-request-a"
    assert second.headers["x-request-id"] == "qa-request-b"


def test_json_formatter_redacts_all_required_secret_extra_fields() -> None:
    logger = logging.getLogger("qa.platform.secret-matrix")
    secret_values = {
        "access_token": "synthetic-access-token-matrix",
        "refresh_token": "synthetic-refresh-token-matrix",
        "password": "synthetic-password-matrix",
        "authorization": "synthetic-authorization-matrix",
        "cookie": "synthetic-cookie-matrix",
        "api_key": "synthetic-api-key-matrix",
        "database_url": (
            "postgresql+psycopg://qa:synthetic-db-url-password-matrix@localhost:5432/qa"
        ),
    }
    record = logger.makeRecord(
        name=logger.name,
        level=logging.ERROR,
        fn=__file__,
        lno=1,
        msg="synthetic structured secret matrix",
        args=(),
        exc_info=None,
        extra=secret_values,
    )

    rendered = JsonFormatter().format(record)
    payload = json.loads(rendered)

    for field_name, secret_value in secret_values.items():
        assert secret_value not in rendered, (
            f"secret value for {field_name!r} leaked in JSON log output"
        )
        assert secret_value not in str(payload[field_name])


def test_json_formatter_preserves_safe_structured_fields() -> None:
    logger = logging.getLogger("qa.platform.structured")
    record = logger.makeRecord(
        name=logger.name,
        level=logging.ERROR,
        fn=__file__,
        lno=1,
        msg="unhandled_application_exception",
        args=(),
        exc_info=None,
        extra={
            "event_name": "unhandled_application_exception",
            "exception_type": "RuntimeError",
            "http_status": 500,
        },
    )

    payload = json.loads(JsonFormatter().format(record))

    assert payload["event_name"] == "unhandled_application_exception"
    assert payload["exception_type"] == "RuntimeError"
    assert payload["http_status"] == 500


def test_unhandled_exception_returns_safe_response_and_structured_log(
    caplog,
    capfd,
) -> None:
    from fastapi import FastAPI

    from app.core.exceptions import register_exception_handlers
    from app.core.request_context import RequestContextMiddleware

    qa_app = FastAPI()
    qa_app.add_middleware(RequestContextMiddleware)
    register_exception_handlers(qa_app)

    @qa_app.get("/qa-unhandled-exception")
    async def raise_unhandled_exception() -> None:
        raise RuntimeError("synthetic-exception-secret")

    caplog.set_level(logging.ERROR, logger="app.core.exceptions")

    async def send_request() -> httpx.Response:
        transport = httpx.ASGITransport(
            app=qa_app,
            raise_app_exceptions=False,
        )
        async with httpx.AsyncClient(
            transport=transport,
            base_url="http://testserver",
        ) as client:
            return await client.get(
                "/qa-unhandled-exception",
                headers={"X-Request-ID": "qa-exception-request"},
            )

    response = asyncio.run(send_request())

    assert response.status_code == 500
    assert response.json()["error"]["code"] == "INTERNAL_ERROR"
    assert response.json()["error"]["message"] == ("An unexpected server error occurred.")
    assert response.json()["error"]["request_id"] == "qa-exception-request"
    assert "synthetic-exception-secret" not in response.text
    assert "synthetic-exception-secret" not in caplog.text

    captured_stderr = capfd.readouterr().err
    assert "synthetic-exception-secret" not in captured_stderr
    exception_json_logs = []
    for line in captured_stderr.splitlines():
        try:
            log_payload = json.loads(line)
        except json.JSONDecodeError:
            continue
        if log_payload.get("event_name") == "unhandled_application_exception":
            exception_json_logs.append(log_payload)

    correlation_failures = []
    if response.headers.get("x-request-id") != "qa-exception-request":
        correlation_failures.append("500 response is missing the X-Request-ID header")
    if not exception_json_logs:
        correlation_failures.append("structured exception JSON log was not emitted")
    elif exception_json_logs[-1].get("request_id") != "qa-exception-request":
        correlation_failures.append("structured exception JSON log is missing request_id")
    assert not correlation_failures, "; ".join(correlation_failures)

    exception_record = next(
        record
        for record in caplog.records
        if getattr(record, "event_name", None) == "unhandled_application_exception"
    )
    assert getattr(exception_record, "exception_type", None) == "RuntimeError"
