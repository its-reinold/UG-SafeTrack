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
    "database_url",
    "dsn",
}
_ASSIGNMENT_PATTERN = re.compile(
    r"(?i)(\b(?:password|passwd|secret|token|authorization|cookie|api[_-]?key|database_url)\b"
    r"\s*[:=]\s*)(['\"]?)([^\s,;&'\"]+)"
)
_BEARER_PATTERN = re.compile(r"(?i)\bBearer\s+[A-Za-z0-9._~+/-]+=*")
_DATABASE_URL_PATTERN = re.compile(r"(?i)(postgresql(?:\+\w+)?://)([^:/@\s]+):([^@/\s]+)@")


def redact_text(value: str) -> str:
    """Redact credentials embedded in log message strings."""
    redacted = _BEARER_PATTERN.sub("Bearer [REDACTED]", value)
    redacted = _DATABASE_URL_PATTERN.sub(r"\1[REDACTED]@", redacted)
    return _ASSIGNMENT_PATTERN.sub(r"\1[REDACTED]", redacted)


def redact_sensitive_data(value: Any) -> Any:
    """Recursively redact sensitive values in mappings and sequences."""
    if isinstance(value, Mapping):
        result: dict[str, Any] = {}
        for key, item in value.items():
            key_text = str(key)
            normalized_key = key_text.lower().replace("-", "_")
            if normalized_key in _SECRET_KEYS:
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
        from app.core.request_context import get_request_id

        request_id = get_request_id()
        if request_id:
            payload["request_id"] = request_id

        for key, item in record.__dict__.items():
            if key not in self._STANDARD_FIELDS and not key.startswith("_"):
                payload[key] = redact_sensitive_data(item)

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
