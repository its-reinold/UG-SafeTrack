"""Security regression tests for structured logging and exception handling."""

from __future__ import annotations

import io
import json
import logging

import pytest
from fastapi import FastAPI

from app.core.logging import JsonFormatter, redact_sensitive_data, redact_text
from tests.qa.client import request


@pytest.mark.parametrize(
    ("field_name", "secret_value"),
    [
        ("password", "synthetic-password-value"),
        ("passwd", "synthetic-passwd-value"),
        ("secret", "synthetic-secret-value"),
        ("token", "synthetic-token-value"),
        ("access_token", "synthetic-access-token-value"),
        ("refresh_token", "synthetic-refresh-token-value"),
        ("authorization", "synthetic-authorization-value"),
        ("cookie", "synthetic-cookie-value"),
        ("set_cookie", "synthetic-set-cookie-value"),
        ("api_key", "synthetic-api-key-value"),
        ("database_url", "postgresql+psycopg://qa:synthetic-url-password@localhost:5432/qa"),
        ("dsn", "synthetic-dsn-value"),
    ],
)
def test_sensitive_structured_fields_are_redacted(
    field_name: str,
    secret_value: str,
) -> None:
    redacted = redact_sensitive_data({field_name: secret_value})

    assert redacted[field_name] == "[REDACTED]"
    assert secret_value not in json.dumps(redacted)


def test_nested_secret_fields_are_redacted_and_safe_values_are_preserved() -> None:
    value = {
        "safe_label": "simulated-demo",
        "nested": [
            {"access_token": "synthetic-nested-token"},
            {"password": "synthetic-nested-password"},
        ],
    }

    redacted = redact_sensitive_data(value)
    rendered = json.dumps(redacted)

    assert "simulated-demo" in rendered
    assert "synthetic-nested-token" not in rendered
    assert "synthetic-nested-password" not in rendered
    assert redacted["nested"][0]["access_token"] == "[REDACTED]"


@pytest.mark.parametrize(
    ("message", "expected"),
    [
        ("Bearer synthetic-bearer-secret", "Bearer [REDACTED]"),
        ("password=synthetic-assignment-secret", "password=[REDACTED]"),
        (
            "postgresql+psycopg://qa:synthetic-db-password@localhost:5432/qa",
            "[REDACTED]",
        ),
        (
            "postgresql://qa@db.internal:5432/qa",
            "[REDACTED]",
        ),
        (
            "postgresql+psycopg://qa@db.internal:5432/qa?sslmode=require&application_name=worker",
            "[REDACTED]",
        ),
    ],
)
def test_supported_sensitive_message_patterns_are_redacted(
    message: str,
    expected: str,
) -> None:
    assert redact_text(message) == expected
    assert "synthetic-" not in redact_text(message)


@pytest.mark.parametrize(
    ("message", "expected"),
    [
        (
            (
                "Connecting to "
                "(postgresql+psycopg://qa:synthetic-password@localhost:5432/qa), then retrying."
            ),
            "Connecting to ([REDACTED]), then retrying.",
        ),
        (
            "Connecting to postgresql://qa@db.internal:5432/qa.",
            "Connecting to [REDACTED].",
        ),
        (
            "target=postgresql+psycopg://qa@db.internal:5432/qa?sslmode=require&application_name=worker&password=synthetic-query-secret;",
            "target=[REDACTED];",
        ),
    ],
)
def test_complete_database_urls_are_redacted_and_preserve_surrounding_text(
    message: str,
    expected: str,
) -> None:
    redacted = redact_text(message)

    assert redacted == expected
    assert "postgresql" not in redacted
    assert "db.internal" not in redacted
    assert "synthetic-" not in redacted


def test_json_formatter_preserves_safe_fields_and_redacts_nested_secret_fields() -> None:
    logger = logging.getLogger("qa.synthetic.logging.nested")
    record = logger.makeRecord(
        name=logger.name,
        level=logging.ERROR,
        fn=__file__,
        lno=1,
        msg="synthetic event",
        args=(),
        exc_info=None,
        extra={
            "event_name": "qa_synthetic_event",
            "request_id": "qa-request-123",
            "nested": {"api_key": "synthetic-extra-api-key"},
        },
    )

    rendered = JsonFormatter().format(record)
    payload = json.loads(rendered)

    assert payload["event_name"] == "qa_synthetic_event"
    assert payload["request_id"] == "qa-request-123"
    assert payload["nested"]["api_key"] == "[REDACTED]"
    assert "synthetic-extra-api-key" not in rendered


def test_json_formatter_redacts_top_level_sensitive_extra_fields() -> None:
    logger = logging.getLogger("qa.synthetic.logging.top-level-secret")
    record = logger.makeRecord(
        name=logger.name,
        level=logging.ERROR,
        fn=__file__,
        lno=1,
        msg="synthetic event",
        args=(),
        exc_info=None,
        extra={
            "password": "synthetic-extra-password",
            "access_token": "synthetic-extra-access-token",
        },
    )

    rendered = JsonFormatter().format(record)
    payload = json.loads(rendered)

    assert "synthetic-extra-password" not in rendered
    assert "synthetic-extra-access-token" not in rendered
    assert payload["password"] == "[REDACTED]"
    assert payload["access_token"] == "[REDACTED]"


def test_unhandled_exception_logs_safe_structured_metadata(
    isolated_api: FastAPI,
) -> None:
    logger = logging.getLogger("app.core.exceptions")
    handler = logging.StreamHandler(io.StringIO())
    handler.setFormatter(JsonFormatter())
    original_level = logger.level
    logger.addHandler(handler)
    logger.setLevel(logging.ERROR)

    try:
        response = request(isolated_api, "GET", "/qa/unhandled-error")
        rendered = handler.stream.getvalue()
    finally:
        logger.removeHandler(handler)
        logger.setLevel(original_level)
        handler.close()

    assert response.status_code == 500
    assert "synthetic-private-exception" not in response.text
    assert "synthetic-private-exception" not in rendered
    log_payloads = [json.loads(line) for line in rendered.splitlines() if line.strip()]
    assert len(log_payloads) == 1
    assert log_payloads[0]["event_name"] == "unhandled_application_exception"
    assert log_payloads[0]["exception_type"] == "RuntimeError"
