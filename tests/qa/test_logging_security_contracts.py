"""Security regression tests for structured logging and exception handling."""

from __future__ import annotations

import json
import logging

import pytest
from fastapi import FastAPI

from app.core.logging import JsonFormatter, redact_sensitive_data, redact_text
from tests.qa.conftest import request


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
        (
            "Authorization: Bearer synthetic-bearer-secret",
            "Authorization: Bearer [REDACTED]",
        ),
        (
            "password=synthetic-assignment-secret",
            "password=[REDACTED]",
        ),
        (
            "postgresql+psycopg://qa:synthetic-db-password@localhost:5432/qa",
            "postgresql+psycopg://[REDACTED]@localhost:5432/qa",
        ),
    ],
)
def test_supported_sensitive_message_patterns_are_redacted(
    message: str,
    expected: str,
) -> None:
    assert redact_text(message) == expected
    assert "synthetic-" not in redact_text(message)


def test_json_formatter_preserves_safe_fields_and_redacts_secret_fields() -> None:
    logger = logging.getLogger("qa.synthetic.logging")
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
            "password": "synthetic-extra-password",
            "nested": {"api_key": "synthetic-extra-api-key"},
        },
    )

    rendered = JsonFormatter().format(record)
    payload = json.loads(rendered)

    assert payload["event_name"] == "qa_synthetic_event"
    assert payload["password"] == "[REDACTED]"
    assert payload["nested"]["api_key"] == "[REDACTED]"
    assert "synthetic-extra-password" not in rendered
    assert "synthetic-extra-api-key" not in rendered


def test_unhandled_exception_does_not_write_exception_message_to_logs(
    isolated_api: FastAPI,
    caplog: pytest.LogCaptureFixture,
) -> None:
    logger_name = "app.core.exceptions"
    caplog.set_level(logging.ERROR, logger=logger_name)

    response = request(isolated_api, "GET", "/qa/unhandled-error")

    assert response.status_code == 500
    assert "unhandled_application_exception" in caplog.text
    assert "RuntimeError" in caplog.text
    assert "synthetic-private-exception" not in caplog.text
