"""Regression tests for environment validation and safe configuration handling."""

from __future__ import annotations

import pytest
from pydantic import SecretStr, ValidationError

from app.core.config import Settings


def test_development_defaults_are_explicit_and_safe(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("APP_ENV", raising=False)
    monkeypatch.delenv("LOG_LEVEL", raising=False)

    settings = Settings(
        _env_file=None,
        database_url=SecretStr("sqlite+pysqlite:///:memory:"),
    )

    assert settings.app_env == "development"
    assert settings.log_level == "INFO"
    assert "sqlite+pysqlite:///:memory:" not in repr(settings)


def test_production_and_test_environments_are_validated_values() -> None:
    production = Settings(
        _env_file=None,
        app_env="production",
        log_level="WARNING",
        database_url=SecretStr("postgresql+psycopg://qa:synthetic@localhost:5432/qa"),
    )
    test = Settings(
        _env_file=None,
        app_env="test",
        log_level="ERROR",
        database_url=SecretStr("sqlite+pysqlite:///:memory:"),
    )

    assert production.app_env == "production"
    assert test.app_env == "test"


@pytest.mark.parametrize("app_env", ["prod", "staging", "", "Production"])
def test_unsupported_app_environment_is_rejected(app_env: str) -> None:
    with pytest.raises(ValidationError):
        Settings(
            _env_file=None,
            app_env=app_env,
            database_url=SecretStr("sqlite+pysqlite:///:memory:"),
        )


@pytest.mark.parametrize("log_level", ["TRACE", "WARN", "verbose", ""])
def test_unsupported_log_level_is_rejected(log_level: str) -> None:
    with pytest.raises(ValidationError):
        Settings(
            _env_file=None,
            app_env="test",
            log_level=log_level,
            database_url=SecretStr("sqlite+pysqlite:///:memory:"),
        )


def test_missing_database_url_fails_without_echoing_environment_values(
    monkeypatch: pytest.MonkeyPatch,
    synthetic_secret: str,
) -> None:
    monkeypatch.delenv("DATABASE_URL", raising=False)

    with pytest.raises(ValidationError) as error:
        Settings(_env_file=None, app_env="test")

    assert "database_url" in str(error.value).lower()
    assert synthetic_secret not in str(error.value)


def test_unsupported_database_driver_is_rejected_without_echoing_url() -> None:
    private_url = "mysql+pymysql://qa:synthetic-driver-password@db.internal/qa"

    with pytest.raises(ValidationError) as error:
        Settings(
            _env_file=None,
            app_env="test",
            database_url=SecretStr(private_url),
        )

    assert "mysql+pymysql" not in str(error.value)
    assert "synthetic-driver-password" not in str(error.value)


def test_invalid_database_url_is_rejected_without_echoing_input() -> None:
    private_value = "not-a-valid-url-synthetic-secret"

    with pytest.raises(ValidationError) as error:
        Settings(
            _env_file=None,
            app_env="test",
            database_url=SecretStr(private_value),
        )

    assert private_value not in str(error.value)
