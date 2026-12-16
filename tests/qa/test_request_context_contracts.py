"""Contract tests for correlation IDs across success, errors, and concurrency."""

from __future__ import annotations

import asyncio
import re

import httpx
import pytest
from fastapi import FastAPI

from app.core.request_context import get_request_id
from tests.qa.conftest import async_request, request


REQUEST_ID_PATTERN = re.compile(r"^[A-Za-z0-9._-]{1,128}$")


def test_missing_client_id_generates_safe_response_id(isolated_api: FastAPI) -> None:
    response = request(isolated_api, "GET", "/qa/health")

    request_id = response.headers["x-request-id"]
    assert response.status_code == 200
    assert REQUEST_ID_PATTERN.fullmatch(request_id)
    assert get_request_id() is None


def test_valid_client_id_is_preserved_in_response_and_request_scope(
    isolated_api: FastAPI,
) -> None:
    request_id = "qa-client-id_01.test"

    response = request(
        isolated_api,
        "GET",
        "/qa/identity",
        headers={"X-Request-ID": request_id},
    )

    assert response.status_code == 200
    assert response.headers["x-request-id"] == request_id
    assert response.json()["request_id"] == request_id
    assert get_request_id() is None


@pytest.mark.parametrize("invalid_id", ["x" * 129, "contains whitespace", ""])
def test_invalid_or_oversized_client_id_is_replaced(
    isolated_api: FastAPI,
    invalid_id: str,
) -> None:
    response = request(
        isolated_api,
        "GET",
        "/qa/health",
        headers={"X-Request-ID": invalid_id},
    )

    generated_id = response.headers["x-request-id"]
    assert response.status_code == 200
    assert generated_id != invalid_id
    assert REQUEST_ID_PATTERN.fullmatch(generated_id)


def test_exact_128_character_request_id_is_accepted(isolated_api: FastAPI) -> None:
    request_id = "a" * 128

    response = request(
        isolated_api,
        "GET",
        "/qa/identity",
        headers={"X-Request-ID": request_id},
    )

    assert response.headers["x-request-id"] == request_id
    assert response.json()["request_id"] == request_id


def test_handled_http_error_keeps_correlation_id_and_does_not_echo_detail(
    isolated_api: FastAPI,
) -> None:
    request_id = "qa-handled-400"

    response = request(
        isolated_api,
        "GET",
        "/qa/handled-error",
        headers={"X-Request-ID": request_id},
    )

    assert response.status_code == 400
    assert response.headers["x-request-id"] == request_id
    assert response.json()["error"]["request_id"] == request_id
    assert response.json()["error"]["code"] == "HTTP_400"
    assert "synthetic-private-detail" not in response.text


def test_unhandled_error_keeps_correlation_id_and_returns_safe_500(
    isolated_api: FastAPI,
) -> None:
    request_id = "qa-unhandled-500"

    response = request(
        isolated_api,
        "GET",
        "/qa/unhandled-error",
        headers={"X-Request-ID": request_id},
    )

    assert response.status_code == 500
    assert response.headers["x-request-id"] == request_id
    assert response.json()["error"]["request_id"] == request_id
    assert response.json()["error"]["code"] == "INTERNAL_ERROR"
    assert "synthetic-private-exception" not in response.text


def test_validation_error_does_not_echo_submitted_value(
    isolated_api: FastAPI,
) -> None:
    private_value = "synthetic-private-value-should-not-be-returned"

    response = request(
        isolated_api,
        "POST",
        "/qa/validation",
        json_body={"name": {"nested": private_value}},
    )

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"
    assert private_value not in response.text


def test_concurrent_requests_keep_context_and_response_ids_isolated(
    isolated_api: FastAPI,
) -> None:
    request_ids = ("qa-concurrent-a", "qa-concurrent-b")

    async def send_concurrent() -> tuple[httpx.Response, httpx.Response]:
        return await asyncio.gather(
            async_request(
                isolated_api,
                "GET",
                "/qa/identity",
                headers={"X-Request-ID": request_ids[0]},
            ),
            async_request(
                isolated_api,
                "GET",
                "/qa/identity",
                headers={"X-Request-ID": request_ids[1]},
            ),
        )

    first, second = asyncio.run(send_concurrent())

    assert first.status_code == second.status_code == 200
    assert first.headers["x-request-id"] == request_ids[0]
    assert second.headers["x-request-id"] == request_ids[1]
    assert first.json()["request_id"] == request_ids[0]
    assert second.json()["request_id"] == request_ids[1]
