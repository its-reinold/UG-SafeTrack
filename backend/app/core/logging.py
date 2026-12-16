"""JSON logging with recursive redaction of common credential fields."""

from __future__ import annotations

import json
import logging
import re
from collections.abc import Mapping, Sequence
from datetime import datetime, timezone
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
_DATABASE_URL_PATTERN = re.compile(
    r"(?i)(postgresql(?:\+\w+)?://)([^:/@\s]+):([^@/\s]+)@"
)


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
            result[key_text] = "[REDACTED]" if normalized_key in _SECRET_KEYS else redact_sensitive_data(item)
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
            "timestamp": datetime.now(timezone.utc).isoformat(),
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

        return json.dumps(payload, ensure_ascii=True, separators=(",", ":"))


def configure_loggini¨¡±•Ù•°èÍÑÈ¤€´ø9½¹”è(€€€€ˆˆ‰%¹ÍÑ…±°)½¸ÍÑÉ•…´¡…¹‘±•È½¸Ñ¡”É½½Ğ±½•È¸ˆˆˆ(€€€É½½Ñ}±½•È€ô±½¥¹œ¹•Ñ1½•È ¤(€€€¥˜¹½Ğ…¹ä¡•Ñ…ÑÑÈ¡¡…¹‘±•È°€‰}Õ}Í…™•ÑÉ…­}©Í½¸ˆ°…±Í”¤™½È¡…¹‘±•È¥¸É½½Ñ}±½•È¹¡…¹‘±•ÉÌ¤è(€€€€€€€¡…¹‘±•È€ô±½¥¹œ¹MÑÉ•…µ!…¹‘±•È ¤(€€€€€€€¡…¹‘±•È¹Í•Ñ½Éµ…ÑÑ•È¡)Í½¹½Éµ…ÑÑ•È ¤¤(€€€€€€€Í•Ñ…ÑÑÈ¡¡…¹‘±•È°€‰}Õ}Í…™•ÑÉ…­}©Í½¸ˆ°QÉÕ”¤(€€€€€€€É½½Ñ}±½•È¹…‘‘!…¹‘±•È¡¡…¹‘±•È¤(€€€É½½Ñ}±½•È¹Í•Ñ1•Ù•°¡±•Ù•°¤(()‘•˜•Ñ}±½•È¡¹…µ”èÍÑÈ¤€´ø±½¥¹œ¹1½•Èè(€€€€ˆˆ‰I•ÑÕÉ¸„ÍÑ…¹‘…É±¥‰É…Éä±½•È™½ÈÑ¡”¹…µ•µ½‘Õ±”¸ˆˆˆ(€€€É•ÑÕÉ¸±½¥¹œ¹•Ñ1½•È¡¹…µ”¤(