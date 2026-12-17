"""Shared exact-scope exception policy for security scanners."""

from __future__ import annotations

import json
import re
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

OWNER = "its-reinold"
COMMON = {"scanner", "reason", "approved_by", "approval_reference", "approved_at", "expires_at"}
FIELDS = {
    "gitleaks": {"fingerprint"},
    "pip-audit": {"advisory_id", "package", "version"},
    "bandit": {"rule_id", "path", "line"},
}
PR_REFERENCE = re.compile(
    r"^https://github\.com/its-reinold/UG-SafeTrack/pull/[1-9][0-9]*"
    r"(?:#pullrequestreview-[1-9][0-9]*)?$"
)


class PolicyError(RuntimeError):
    pass


def timestamp(value: Any, field: str) -> datetime:
    if not isinstance(value, str) or not value.strip():
        raise PolicyError(f"Exception {field} must be an ISO-8601 timestamp.")
    try:
        result = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise PolicyError(f"Exception {field} is not a valid timestamp.") from exc
    if result.tzinfo is None or result.utcoffset() is None:
        raise PolicyError(f"Exception {field} must include a UTC offset.")
    return result.astimezone(UTC)


def validate_exception(record: dict[str, Any], now: datetime | None = None) -> None:
    scanner = record.get("scanner")
    if scanner not in FIELDS:
        raise PolicyError("Unsupported exception scanner.")
    if set(record) != COMMON | FIELDS[scanner]:
        raise PolicyError(f"Exception for {scanner} has missing or unexpected fields.")
    for key in FIELDS[scanner]:
        value = record.get(key)
        if (
            value is None
            or value == ""
            or value == "*"
            or (isinstance(value, str) and ("*" in value or "?" in value))
        ):
            raise PolicyError(f"Exception identity {key} must be exact and non-empty.")
    if not isinstance(record.get("reason"), str) or len(record["reason"].strip()) < 20:
        raise PolicyError("Exception reason must contain at least 20 characters.")
    if record.get("approved_by") != OWNER:
        raise PolicyError("Only the Project Owner may approve an exception.")
    ref = record.get("approval_reference")
    if not isinstance(ref, str) or not PR_REFERENCE.fullmatch(ref):
        raise PolicyError("Exception must reference a specific Owner-reviewed PR.")
    approved = timestamp(record.get("approved_at"), "approved_at")
    expires = timestamp(record.get("expires_at"), "expires_at")
    current = now or datetime.now(UTC)
    if current.tzinfo is None or current.utcoffset() is None:
        raise PolicyError("Exception validation clock must be timezone-aware.")
    current = current.astimezone(UTC)
    if approved > current or expires <= current or expires <= approved:
        raise PolicyError("Exception approval/expiry timestamps are invalid or expired.")
    if expires - approved > timedelta(days=30):
        raise PolicyError("Scanner exceptions may not exceed 30 days.")


def load_exceptions(root: Path) -> list[dict[str, Any]]:
    path = root / ".github" / "security-exceptions.json"
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise PolicyError("Security exception registry is missing or invalid.") from exc
    if not isinstance(data, dict) or set(data) != {"schema_version", "exceptions"}:
        raise PolicyError("Security exception registry schema is invalid.")
    if data.get("schema_version") != 1 or not isinstance(data.get("exceptions"), list):
        raise PolicyError("Unsupported security exception registry schema.")
    seen: set[tuple[Any, ...]] = set()
    records: list[dict[str, Any]] = []
    now = datetime.now(UTC)
    for item in data["exceptions"]:
        if not isinstance(item, dict):
            raise PolicyError("Exception registry items must be JSON objects.")
        validate_exception(item, now)
        identity = (item["scanner"], *(item[k] for k in sorted(FIELDS[item["scanner"]])))
        if identity in seen:
            raise PolicyError("Duplicate exception identity is not permitted.")
        seen.add(identity)
        records.append(item)
    return records


def matches(scanner: str, finding: dict[str, Any], exception: dict[str, Any]) -> bool:
    if exception.get("scanner") != scanner:
        return False
    if scanner == "gitleaks":
        return finding.get("fingerprint") == exception.get("fingerprint")
    if scanner == "pip-audit":
        package = str(finding.get("package", "")).casefold().replace("_", "-")
        approved = str(exception.get("package", "")).casefold().replace("_", "-")
        return (
            finding.get("advisory_id") == exception.get("advisory_id")
            and package == approved
            and finding.get("version") == exception.get("version")
        )
    if scanner == "bandit":
        return (
            finding.get("rule_id") == exception.get("rule_id")
            and finding.get("path") == exception.get("path")
            and finding.get("line") == exception.get("line")
        )
    return False


def approved_exception(
    scanner: str, finding: dict[str, Any], exceptions: list[dict[str, Any]]
) -> dict[str, Any] | None:
    return next((item for item in exceptions if matches(scanner, finding, item)), None)
