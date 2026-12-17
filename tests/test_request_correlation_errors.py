"""Regression coverage for request correlation across handled and unhandled errors."""

from __future__ import annotations

import asyncio
import json
import logging
import re
from collections.abc import Iterator
from contextlib import contextmanager

import httpx
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from app.core.exceptions import register_exception_handlers
from app.core.logging import JsonFormatter
from app.core.request_context import RequestContextMiddleware


class _RequiredPayload(BaseModel):
    name: str


class _JsonCaptureHandler(logging.Handler):
    """Capture the exact JSON representation produced by JsonFormatter."""

    def __init__(self) -> None:
        super().__init__(level=logging.INFO)
        self.rendered: list[str] = []
        self.payloads: list[dict[str, object]] = []
        self.setFormatter(JsonFormatter())

    def emit(self, record: logging.LogRecord) -> None:
        rendered = self.format(record)
        self.rendered.append(rendered)
        self.payloads.append(json.loads(rendered))


@contextmanager
def _capture_request_logs() -> Iterator[_JsonCaptureHandler]:
    handler = _JsonCaptureHandler()
    loggers = (
        logging.getLogger("app.core.exceptions"),
        logging.getLogger("app.core.request_context"),
    )
    original_levels = [logger.level for logger in loggers]
    for logger in loggers:
        logger.addHandler(handler)
        logger.setLevel(logging.INFO)

    try:
        yield handler
    finally:
        for logger, original_level in zip(loggers, original_levels, strict=True):
            logger.removeHandler(handler)
            logger.setLevel(original_level)


def _make_app() -> FastAPI:
    qa_app = FastAPI()
    qa_app.add_middleware(RequestContextMiddleware)
    register_exception_handlers(qa_app)

    @qa_app.get("/unhandled")
    async def raise_unhandled_exception() -> None:
        raise RuntimeError("synthetic-private-exception-message")

    @qa_app.get("/errors/{status_code}")
    async def raise_http_error(status_code: int) -> None:
        if status_code == 503:
            raise HTTPException(
                status_code=503,
                detail={
                    "code": "DATABASE_UNAVAILABLE",
                    "message": "Database is not ready; password=synthetic-private-db-password",
                },
            )
        raise HTTPException(status_code=status_code, detail="synthetic-private-detail")

    @qa_app.post("/validation")
    async def validate_payload(payload: _RequiredPayload) -> dict[str, str]:
        return {"name": payload.name}

    @qa_app.get("/users/{user_id}/unhandled")
    async def raise_path_exception(user_id: str) -> None:
        raise RuntimeError("synthetic-private-exception-message")

    @qa_app.get("/health")
    async def health() -> dict[str, str]:
        return {"status": "ok"}

    return qa_app


async def _send_request(
    qa_app: FastAPI,
    method: str,
    path: str,
    *,
    headers: dict[str, str] | None = None,
    json_body: dict[str, object] | None = None,
) -> httpx.Response:
    transport = httpx.ASGITransport(app=qa_app, raise_app_exceptions=False)
    async with httpx.AsyncClient(
        transport=transport,
        base_url="http://testserver",
    ) as client:
        return await client.request(method, path, headers=headers, json=json_body)


def _send(
    qa_app: FastAPI,
    method: str,
    path: str,
    *,
    headers: dict[str, str] | None = None,
    json_body: dict[str, object] | None = None,
) -> httpx.Response:
    return asyncio.run(
        _send_request(
            qa_app,
            method,
            path,
            headers=headers,
            json_body=json_body,
        )
    )


def _request_id_headers(response: httpx.Response) -> list[str]:
    return [
        value.decode("ascii")
        for key, value in response.headers.raw
        if key.lower() == b"x-request-id"
    ]


def _events(
    capture: _JsonCaptureHandler,
    event_name: str,
) -> list[dict[str, object]]:
    return [payload for payload in capture.payloads if payload.get("event_name") == event_name]


def test_unhandled_500_keeps_client_request_id_in_body_header_and_json_log() -> None:
    qa_app = _make_app()
    supplied_id = "qa-unhandled-client-500"

    with _capture_request_logs() as capture:
        response = _send(
            qa_app,
            "GET",
            "/unhandled",
            headers={"X-Request-ID": supplied_id},
        )

    error = response.json()["error"]
    assert response.status_code == 500
    assert error["code"] == "INTERNAL_ERROR"
    assert error["message"] == "An unexpected server error occurred."
    assert error["request_id"] == supplied_id
    assert _request_id_headers(response) == [supplied_id]

    exception_logs = _events(capture, "unhandled_application_exception")
    assert len(exception_logs) == 1
    assert exception_logs[0]["request_id"] == supplied_id
    exception_log_text = capture.rendered[capture.payloads.index(exception_logs[0])]
    assert exception_log_text.count('"request_id"') == 1

    completion_logs = _events(capture, "http_request_completed")
    assert len(completion_logs) == 1
    assert completion_logs[0]["request_id"] == supplied_id
    assert completion_logs[0]["http_status"] == 500

    assert "synthetic-private-exception-message" not in response.text
    assert all(
        "synthetic-private-exception-message" not in rendered for rendered in capture.rendered
    )


def test_unhandled_500_uses_generated_request_id_when_client_omits_header() -> None:
    qa_app = _make_app()

    with _capture_request_logs() as capture:
        response = _send(qa_app, "GET", "/unhandled")

    error = response.json()["error"]
    generated_id = error["request_id"]

    assert response.status_code == 500
    assert isinstance(generated_id, str)
    assert re.fullmatch(r"[A-Za-z0-9._-]{1,128}", generated_id)
    assert _request_id_headers(response) == [generated_id]

    exception_logs = _events(capture, "unhandled_application_exception")
    assert len(exception_logs) == 1
    assert exception_logs[0]["request_id"] == generated_id


def test_handled_400_404_422_and_503_keep_the_same_correlation_contract() -> None:
    qa_app = _make_app()
    cases = (
        ("GET", "/errors/400", 400, "HTTP_400", "qa-http-400"),
        ("GET", "/errors/404", 404, "HTTP_404", "qa-http-404"),
        ("POST", "/validation", 422, "VALIDATION_ERROR", "qa-http-422"),
        ("GET", "/errors/503", 503, "DATABASE_UNAVAILABLE", "qa-http-503"),
    )

    with _capture_request_logs():
        for method, path, status, error_code, request_id in cases:
            response = _send(
                qa_app,
                method,
                path,
                headers={"X-Request-ID": request_id},
                json_body={} if method == "POST" else None,
            )

            assert response.status_code == status
            assert response.json()["error"]["code"] == error_code
            assert response.json()["error"]["request_id"] == request_id
            assert _request_id_headers(response) == [request_id]

    assert "synthetic-private-detail" not in response.text
    assert "synthetic-private-db-password" not in response.text
    assert response.json()["error"]["message"] == "The service is temporarily unavailable."


def test_concurrent_unhandled_errors_keep_request_ids_isolated() -> None:
    qa_app = _make_app()
    supplied_ids = ("qa-concurrent-500-a", "qa-concurrent-500-b")

    async def send_concurrent() -> tuple[httpx.Response, httpx.Response]:
        transport = httpx.ASGITransport(app=qa_app, raise_app_exceptions=False)
        async with httpx.AsyncClient(
            transport=transport,
            base_url="http://testserver",
        ) as client:
            return await asyncio.gather(
                client.get("/unhandled", headers={"X-Request-ID": supplied_ids[0]}),
                client.get("/unhandled", headers={"X-Request-ID": supplied_ids[1]}),
            )

    with _capture_request_logs() as capture:
        responses = asyncio.run(send_concurrent())

    for response, request_id in zip(responses, supplied_ids, strict=True):
        assert response.status_code == 500
        assert response.json()["error"]["request_id"] == request_id
        assert _request_id_headers(response) == [request_id]

    exception_ids = {
        str(payload["request_id"])
        for payload in _events(capture, "unhandled_application_exception")
    }
    assert exception_ids == set(supplied_ids)


def test_request_completion_logging_remains_functional_for_normal_response() -> None:
    qa_app = _make_app()
    supplied_id = "qa-request-completion-200"

    with _capture_request_logs() as capture:
        response = _send(
            qa_app,
            "GET",
            "/health",
            headers={"X-Request-ID": supplied_id},
        )

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
    assert _request_id_headers(response) == [supplied_id]

    completion_logs = _events(capture, "http_request_completed")
    assert len(completion_logs) == 1
    assert completion_logs[0]["request_id"] == supplied_id
    assert completion_logs[0]["http_status"] == 200


def test_malformed_non_ascii_request_id_is_replaced_not_lossily_decoded() -> None:
    captured: dict[str, str] = {}
    messages: list[dict[str, object]] = []

    async def app(scope: dict[str, object], receive: object, send: object) -> None:
        captured["request_id"] = str(scope["state"]["request_id"])
        await send({"type": "http.response.start", "status": 200, "headers": []})  # type: ignore[operator]
        await send({"type": "http.response.body", "body": b""})  # type: ignore[operator]

    async def receive() -> dict[str, object]:
        return {"type": "http.request", "body": b"", "more_body": False}

    async def send(message: dict[str, object]) -> None:
        messages.append(message)

    scope: dict[str, object] = {
        "type": "http",
        "asgi": {"version": "3.0"},
        "http_version": "1.1",
        "method": "GET",
        "scheme": "http",
        "path": "/health",
        "raw_path": b"/health",
        "query_string": b"",
        "headers": [(b"x-request-id", b"valid-prefix-\xff-suffix")],
        "server": ("testserver", 80),
        "client": ("127.0.0.1", 12345),
        "state": {},
    }
    middleware = RequestContextMiddleware(app)  # type: ignore[arg-type]
    asyncio.run(middleware(scope, receive, send))  # type: ignore[arg-type]

    generated_id = captured["request_id"]
    assert generated_id != "valid-prefix--suffix"
    assert re.fullmatch(r"[A-Za-z0-9._-]{1,128}", generated_id)
    response_headers = messages[0]["headers"]
    assert isinstance(response_headers, list)
    assert (b"x-request-id", generated_id.encode("ascii")) in response_headers


def test_raw_path_segments_are_not_written_to_request_or_exception_logs() -> None:
    qa_app = _make_app()
    secret_path_segment = "synthetic-reset-token-in-url"

    with _capture_request_logs() as capture:
        response = _send(qa_app, "GET", f"/users/{secret_path_segment}/unhandled")

    assert response.status_code == 500
    assert secret_path_segment not in json.dumps(capture.payloads)
    exception_logs = _events(capture, "unhandled_application_exception")
    completion_logs = _events(capture, "http_request_completed")
    assert exception_logs[0]["http_path"] == "/users/{user_id}/unhandled"
    assert completion_logs[0]["http_path"] == "/users/{user_id}/unhandled"
