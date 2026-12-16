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
