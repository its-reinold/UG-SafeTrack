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


def _format_json_payload(
    message: str,
    *,
    extra: dict[str, object] | None = None,
) -> dict[str, object]:
    """Format a synthetic log record and return its JSON payload."""
    logger = logging.getLogger("qa.platform.database-url")
    record = logger.makeRecord(
        name=logger.name,
        level=logging.ERROR,
        fn=__file__,
        lno=1,
        msg=message,
        args=(),
        exc_info=None,
        extra=extra or {},
    )
    return json.loads(JsonFormatter().format(record))


def test_db_url_01_redacts_postgresql_url_without_password() -> None:
    url = "postgresql://app_user@db.internal:5432/ug_safetrack"
    payload = _format_json_payload(f"connecting to {url}")

    assert payload["message"] == "connecting to [REDACTED]"
    assert url not in json.dumps(payload)
    assert "app_user" not in json.dumps(payload)
    assert "db.internal" not in json.dumps(payload)
    assert "ug_safetrack" not in json.dumps(payload)


def test_db_url_02_redacts_complete_postgresql_url_with_credentials() -> None:
    url = "postgresql://app_user:synthetic-password@db.internal:5432/ug_safetrack"
    payload = _format_json_payload(f"connection failed: {url}")

    assert payload["message"] == "connection failed: [REDACTED]"
    assert url not in json.dumps(payload)
    assert "app_user" not in json.dumps(payload)
    assert "synthetic-password" not in json.dumps(payload)
    assert "db.internal" not in json.dumps(payload)
    assert "ug_safetrack" not in json.dumps(payload)


def test_db_url_03_redacts_sqlalchemy_postgresql_driver_url() -> None:
    url = "postgresql+psycopg://app_user:synthetic-secret@db:5432/ug_safetrack"
    payload = _format_json_payload(f"SQLAlchemy connection: {url}")

    assert payload["message"] == "SQLAlchemy connection: [REDACTED]"
    assert url not in json.dumps(payload)
    assert "synthetic-secret" not in json.dumps(payload)


def test_db_url_04_redacts_complete_url_including_query_parameters() -> None:
    url = (
        "postgresql+psycopg://app_user@db.internal:5432/ug_safetrack"
        "?sslmode=require&application_name=worker&password=synthetic-query-secret"
    )
    payload = _format_json_payload(f"database target={url}")

    assert payload["message"] == "database target=[REDACTED]"
    assert url not in json.dumps(payload)
    assert "sslmode" not in json.dumps(payload)
    assert "application_name" not in json.dumps(payload)
    assert "synthetic-query-secret" not in json.dumps(payload)


def test_db_url_05_preserves_surrounding_text_and_punctuation() -> None:
    url = "postgresql://app_user@db.internal:5432/ug_safetrack"
    message = f"Connecting to ({url}), then retrying."
    payload = _format_json_payload(message)

    assert payload["message"] == "Connecting to ([REDACTED]), then retrying."
    assert url not in json.dumps(payload)


def test_db_url_06_redacts_multiple_database_urls_in_one_message() -> None:
    first = "postgresql://reader@read-db:5432/warehouse"
    second = "postgresql+psycopg://writer:synthetic-secret@write-db:5432/ledger?sslmode=require"
    payload = _format_json_payload(f"read={first}; write={second}.")

    assert payload["message"] == "read=[REDACTED]; write=[REDACTED]."
    assert first not in json.dumps(payload)
    assert second not in json.dumps(payload)
    assert "read-db" not in json.dumps(payload)
    assert "write-db" not in json.dumps(payload)


def test_db_url_07_redacts_urls_in_nested_structured_text_values() -> None:
    url = "postgresql://service@db.internal:5432/ug_safetrack?sslmode=require"
    payload = _format_json_payload(
        "structured diagnostic",
        extra={
            "diagnostics": {
                "connection_message": f"unable to connect to {url}; retry scheduled",
                "nested": [{"detail": f"secondary target: {url}"}],
            }
        },
    )

    diagnostics = payload["diagnostics"]
    assert isinstance(diagnostics, dict)
    assert diagnostics["connection_message"] == ("unable to connect to [REDACTED]; retry scheduled")
    nested = diagnostics["nested"]
    assert isinstance(nested, list)
    assert nested[0]["detail"] == "secondary target: [REDACTED]"
    assert url not in json.dumps(payload)
    assert "db.internal" not in json.dumps(payload)


def test_db_url_08_preserves_safe_text_without_database_url() -> None:
    message = "service connected successfully; retry_count=2"
    payload = _format_json_payload(message)

    assert payload["message"] == message



def test_authorization_basic_credentials_are_fully_redacted() -> None:
    message = "request failed: Authorization: Basic synthetic-basic-auth-secret"
    payload = _format_json_payload(message)

    assert payload["message"] == "request failed: Authorization: [REDACTED]"
    assert "synthetic-basic-auth-secret" not in json.dumps(payload)


def test_quoted_secret_assignments_with_whitespace_are_fully_redacted() -> None:
    message = 'authentication failed password="synthetic secret with spaces"'
    payload = _format_json_payload(message)

    assert payload["message"] == "authentication failed password=[REDACTED]"
    assert "synthetic secret with spaces" not in json.dumps(payload)


def test_free_text_dsn_and_connection_string_are_fully_redacted() -> None:
    dsn = "DSN=analytics;UID=synthetic-user;PWD=synthetic-password;Server=private-db"
    connection = "connection string='Host=private-db User=synthetic-user Password=secret value'"
    payload = _format_json_payload(f"dsn target: {dsn}; {connection}")

    assert "analytics" not in json.dumps(payload)
    assert "synthetic-user" not in json.dumps(payload)
    assert "synthetic-password" not in json.dumps(payload)
    assert "private-db" not in json.dumps(payload)
    assert "secret value" not in json.dumps(payload)


def test_non_postgresql_database_urls_are_fully_redacted() -> None:
    url = "mysql+pymysql://synthetic-user:synthetic-password@db.internal:3306/app"
    payload = _format_json_payload(f"database connection failed: {url}")

    assert payload["message"] == "database connection failed: [REDACTED]"
    assert url not in json.dumps(payload)
    assert "synthetic-password" not in json.dumps(payload)


def test_unsupported_bytes_and_custom_objects_are_not_stringified_into_logs() -> None:
    class _SecretObject:
        def __str__(self) -> str:
            return "synthetic-custom-object-secret"

        def __repr__(self) -> str:
            return "synthetic-custom-object-secret"

    payload = _format_json_payload(
        "safe message",
        extra={
            "binary_payload": b"synthetic-binary-secret",
            "opaque_payload": _SecretObject(),
            "safe_count": 3,
        },
    )

    rendered = json.dumps(payload)
    assert "synthetic-binary-secret" not in rendered
    assert "synthetic-custom-object-secret" not in rendered
    assert payload["binary_payload"] == "[REDACTED]"
    assert payload["opaque_payload"] == "[UNSERIALIZABLE]"
    assert payload["safe_count"] == 3
