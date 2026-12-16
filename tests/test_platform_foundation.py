from collections.abc import Generator

import pytest
from pydantic import SecretStr, ValidationError
from sqlalchemy.orm import Session

from app.core.config import Settings
from app.core.logging import redact_sensitive_data, redact_text
from app.core.request_context import is_valid_request_id
from app.db import session as session_module


def test_settings_require_database_url_without_echoing_secrets(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.delenv("DATABASE_URL", raising=False)
    with pytest.raises(ValidationError) as error:
        Settings(_env_file=None, app_env="test")

    assert "database_url" in str(error.value)
    assert "local_dev_only" not in str(error.value)


def test_settings_mask_database_url_and_reject_unsupported_driver() -> None:
    secret_url = "postgresql+psycopg://demo:synthetic-secret@localhost:5432/demo"
    settings = Settings(
        _env_file=None,
        app_env="test",
        database_url=SecretStr(secret_url),
    )

    assert "synthetic-secret" not in repr(settings)
    assert settings.database_url.get_secret_value() == secret_url

    with pytest.raises(ValidationError):
        Settings(
            _env_file=None,
            app_env="test",
            database_url=SecretStr("mysql+pymysql://demo:secret@localhost/demo"),
        )


def test_get_db_closes_session_without_implicit_commit(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    class FakeSession:
        closed = False
        committed = False

        def close(self) -> None:
            self.closed = True

        def commit(self) -> None:
            self.committed = True

    fake_session = FakeSession()
    monkeypatch.setattr(session_module, "SessionLocal", lambda: fake_session)
    dependency: Generator[Session, None, None] = session_module.get_db()

    yielded = next(dependency)
    assert yielded is fake_session
    with pytest.raises(StopIteration):
        next(dependency)

    assert fake_session.closed is True
    assert fake_session.committed is False


def test_sensitive_values_are_redacted_recursively() -> None:
    payload = {
        "password": "synthetic-password",
        "nested": {"access_token": "synthetic-token"},
        "message": "Authorization: Bearer synthetic-bearer",
    }

    redacted = redact_sensitive_data(payload)

    assert "synthetic-password" not in str(redacted)
    assert "synthetic-token" not in str(redacted)
    assert "synthetic-bearer" not in str(redacted)
    assert "synthetic-secret" not in redact_text(
        "DATABASE_URL=postgresql+psycopg://demo:synthetic-secret@localhost/demo"
    )


def test_request_id_validation_rejects_whitespace_and_control_characters() -> None:
    assert is_valid_request_id("client-id_123.abc") is True
    assert is_valid_request_id("not a valid id") is False
    assert is_valid_request_id("bad\nheader") is False
    assert is_valid_request_id("x" * 129) is False


def test_http_errors_use_safe_standard_envelope() -> None:
    from tests.api_client import request_api

    response = request_api("GET", "/not-a-real-route")

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "HTTP_404"
    assert response.json()["error"]["request_id"] == response.headers["x-request-id"]
    assert "detail" not in response.json()
