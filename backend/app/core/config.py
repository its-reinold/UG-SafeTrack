"""Validated environment-backed application settings."""

from functools import lru_cache
from typing import Literal

from pydantic import SecretStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy.engine import make_url
from sqlalchemy.exc import ArgumentError


class Settings(BaseSettings):
    """Runtime settings with secrets masked in representations."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
        hide_input_in_errors=True,
    )

    app_env: Literal["development", "test", "production"] = "development"
    database_url: SecretStr
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = "INFO"

    @field_validator("database_url")
    @classmethod
    def validate_database_url(cls, value: SecretStr) -> SecretStr:
        """Accept only PostgreSQL/psycopg or SQLite URLs."""
        raw_url = value.get_secret_value()
        try:
            parsed = make_url(raw_url)
        except (ArgumentError, ValueError) as exc:
            raise ValueError("DATABASE_URL must be a valid SQLAlchemy URL.") from exc

        allowed_drivers = {"postgresql+psycopg", "sqlite", "sqlite+pysqlite"}
        if parsed.drivername not in allowed_drivers:
            raise ValueError("DATABASE_URL must use PostgreSQL/psycopg or SQLite.")
        if parsed.drivername == "postgresql+psycopg" and not parsed.host:
            raise ValueError("DATABASE_URL must include a database host.")
        return value


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return the process-wide validated settings instance."""
    return Settings()
