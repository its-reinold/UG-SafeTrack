"""Smoke-test the local Compose API using the Python standard library only."""

from __future__ import annotations

import json
import os
import sys
import time
from urllib.error import HTTPError, URLError
from urllib.request import urlopen

BASE_URL = os.environ.get("UGS_API_BASE_URL", "http://127.0.0.1:18000").rstrip("/")
STARTUP_TIMEOUT_SECONDS = 120


def get_json(path: str) -> tuple[int, dict[str, object]]:
    """Request a local API endpoint and decode its JSON response."""
    with urlopen(f"{BASE_URL}{path}", timeout=5) as response:
        return response.status, json.loads(response.read().decode("utf-8"))


def main() -> int:
    """Wait for database-backed readiness, then verify liveness."""
    deadline = time.monotonic() + STARTUP_TIMEOUT_SECONDS
    last_error: Exception | None = None

    while time.monotonic() < deadline:
        try:
            status_code, payload = get_json("/ready")
            if status_code == 200 and payload == {
                "status": "ready",
                "dependencies": {"database": "ok"},
            }:
                break
            last_error = RuntimeError(
                f"Unexpected /ready response: HTTP {status_code}, {payload!r}"
            )
        except (HTTPError, URLError, TimeoutError, OSError, ValueError) as exc:
            last_error = exc
        time.sleep(1)
    else:
        print(
            f"FAIL: /ready did not succeed within {STARTUP_TIMEOUT_SECONDS}s: "
            f"{last_error!r}",
            file=sys.stderr,
        )
        return 1

    try:
        status_code, payload = get_json("/health")
    except (HTTPError, URLError, TimeoutError, OSError, ValueError) as exc:
        print(f"FAIL: /health request failed: {exc!r}", file=sys.stderr)
        return 1

    if status_code != 200 or payload != {"status": "ok"}:
        print(
            f"FAIL: unexpected /health response: HTTP {status_code}, {payload!r}",
            file=sys.stderr,
        )
        return 1

    print("PASS: Docker Compose backend /ready returned PostgreSQL-ready.")
    print("PASS: Docker Compose backend /health returned process liveness.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
