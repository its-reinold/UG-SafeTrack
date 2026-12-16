"""Regression tests for structured-log credential redaction."""

from __future__ import annotations

import json
import logging

from app.core.logging import JsonFormatter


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

    leaked_fields = [
        field_name for field_name, secret_value in secret_values.items() if secret_value in rendered
    ]
    assert not leaked_fields, "secret values leaked in JSON log output for fields: " + ", ".join(
        leaked_fields
    )
    for field_name, secret_value in secret_values.items():
        assert secret_value not in str(payload[field_name])


def test_json_formatter_redacts_normalized_nested_secret_field_names() -> None:
    logger = logging.getLogger("qa.platform.secret-aliases")
    record = logger.makeRecord(
        name=logger.name,
        level=logging.ERROR,
        fn=__file__,
        lno=1,
        msg="synthetic nested secret aliases",
        args=(),
        exc_info=None,
        extra={
            "API Key": "synthetic-api-key-alias",
            "X-API-Key": "synthetic-x-api-key-alias",
            "nested": {
                "access-token": "synthetic-access-token-alias",
                "refresh token": "synthetic-refresh-token-alias",
                "safe_label": "visible",
            },
        },
    )

    rendered = JsonFormatter().format(record)
    payload = json.loads(rendered)

    for secret in (
        "synthetic-api-key-alias",
        "synthetic-x-api-key-alias",
        "synthetic-access-token-alias",
        "synthetic-refresh-token-alias",
    ):
        assert secret not in rendered

    assert payload["API Key"] == "[REDACTED]"
    assert payload["X-API-Key"] == "[REDACTED]"
    assert payload["nested"]["access-token"] == "[REDACTED]"
    assert payload["nested"]["refresh token"] == "[REDACTED]"
    assert payload["nested"]["safe_label"] == "visible"
