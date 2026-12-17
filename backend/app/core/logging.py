"""JSON logging with recursive redaction of common credential fields."""

from __future__ import annotations

import json
import logging
import re
from collections.abc import Mapping, Sequence
from datetime import UTC, datetime
from typing import Any

_SECRET_KEYS = {
    "password",
    "passwd",
    "secret",
    "token",
    "access_token",
    "refresh_token",
    "authorization",
    "cookie",
    "set_cookie",
    "api_key",
    "x_api_key",
    "database_url",
    "db_url",
    "dsn",
    "connection_string",
}
_SECRET_KEYS_COMPACT = {key.replace("_", "") for key in _SECRET_KEYS}
_ASSIGNMENT_PATTERN = re.compile(
    r"(?i)(\b(?:password|passwd|secret|token|access[_\s-]?token|"
    r"refresh[_\s-]?token|authorization|cookie|set[_\s-]?cookie|"
    r"x?[_\s-]?api[_\s-]?key|database[_\s-]?url|db[_\s-]?url|dsn)\b"
    r"\s*[:=]\s*)(?:Bearer\s+)?(['\"]?)([^\s,;&'\"]+)"
)
_BEARER_PATTERN = re.compile(r"(?i)\bBearer\s+[A-Za-z0-9._~+/-]+=*")
_DATABASE_URL_PATTERN = re.compile(
    r"(?i)(?<![a-z0-9+.-])(?:postgres|postgresql)(?:\+[a-z0-9_.-]+)?://[^\s\"'<>]+"
)


def _normalize_field_name(key: object) -> str:
    """Normalize structured field names before comparing sensitive-key aliases."""
    return re.sub(r"[^a-z0-9]+", "_", str(key).strip().lower()).strip("_")


def _is_sensitive_key(key: object) -> bool:
    """Return whether a structured field name identifies a credential."""
    normalized_key = _normalize_field_name(key)
    return normalized_key in _SECRET_KEYS or normalized_key.replace("_", "") in _SECRET_KEYS_COMPACT


def _replace_database_url(match: re.Match[str]) -> str:
    """Replace a complete database URL while retaining adjacent punctuation."""
    url = match.group(0)
    trailing_punctuation = ""
    while url and url[-1] in ".,;:!?)]}":
        trailing_punctuation = url[-1] + trailing_punctuation
        url = url[:-1]
    if not url:
        return match.group(0)
    return f"[REDACTED]{trailing_punctuation}"


def redact_text(value: str) -> str:
    """Redact complete database URLs and credentials embedded in log messages."""
    redacted = _DATABASE_URL_PATTERN.sub(_replace_database_url, value)
    redacted = _ASSIGNMENT_PATTERN.sub(r"\1[REDACTED]", redacted)
    return _BEARER_PATTERN.sub("Bearer [REDACTED]", redacted)


def redact_sensitive_data(value: Any) -> Any:
    """Recursively redact sensitive values in mappings and sequences."""
    if isinstance(value, Mapping):
        result: dict[str, Any] = {}
        for key, item in value.items():
            key_text = str(key)
            if _is_sensitive_key(key_text):
                result[key_text] = "[REDACTED]"
            else:
                result[key_text] = redact_sensitive_data(item)
        return result
    if isinstance(value, str):
        return redact_text(value)
    if isinstance(value, Sequence) and not isinstance(value, (str, bytes, bytearray)):
        return [redact_sensitive_data(item) for item in value]
    return value


class JsonFormatter(logging.Formatter):
    """Serialize log records as compact JSON without exception payloads."""

    _STANDARD_FIELDS = frozenset(logging.makeLogRecord({}).__dict__) | {
        "message",
        "asctime",
    }

    def format(self, record: logging.LogRecord) -> str:
        payload: dict[str, Any] = {
            "timestamp": datetime.now(UTC).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": redact_text(record.getMessage()),
        }

        extra_fields = {
            key: item
            for key, item in record.__dict__.items()
            if key not in self._STANDARD_FIELDS and not key.startswith("_")
        }
        explicit_request_id = extra_fields.pop("request_id", None)

        from app.core.request_context import get_request_id, is_valid_request_id

        request_id = (
            explicit_request_id
            if isinstance(explicit_request_id, str) and is_valid_request_id(explicit_request_id)
            else get_request_id()
        )
        if isinstance(request_id, str) and is_valid_request_id(request_id):
            payload["request_id"] = request_id

        payload.update(redact_sensitive_data(extra_fields))

        return json.dumps(payload, ensure_ascii=True, separators=(",", ":"), default=str)


class _JsonStreamHandler(logging.StreamHandler[Any]):
    """Marker handler used to avoid installing duplicate JSON handlers."""

    _ug_safetrack_json = True


def configure_logging(level: str) -> None:
    """Install one JSON stream handler on the root logger."""
    root_logger = logging.getLogger()
    if not any(isinstance(handler, _JsonStreamHandler) for handler in root_logger.handlers):
        handler = _JsonStreamHandler()
        handler.setFormatter(JsonFormatter())
        root_logger.addHandler(handler)
    root_logger.setLevel(level)


def get_logger(name: str) -> logging.Logger:
    """Return a standard library logger for the named module."""
    return logging.getLogger(name)
