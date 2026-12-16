"""Validate the runtime contract before the independent QA suite runs."""

from __future__ import annotations

import argparse
import os
import sys

from sqlalchemy.engine import make_url


def main() -> int:
    """Check Python 3.12 and the expected configured SQLAlchemy dialect."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--expected-dialect",
        choices=("sqlite", "postgresql"),
        required=True,
        help="Database dialect expected by this test job.",
    )
    args = parser.parse_args()

    if sys.version_info[:2] != (3, 12):
        print(
            "ERROR: QA suite requires Python 3.12; "
            f"found {sys.version_info.major}.{sys.version_info.minor}.",
            file=sys.stderr,
        )
        return 2

    raw_database_url = os.environ.get("DATABASE_URL")
    if not raw_database_url:
        print("ERROR: DATABASE_URL is required for QA tests.", file=sys.stderr)
        return 2

    try:
        url = make_url(raw_database_url)
    except Exception:
        print("ERROR: DATABASE_URL is not a valid SQLAlchemy URL.", file=sys.stderr)
        return 2

    dialect = url.get_backend_name()
    expected = args.expected_dialect
    if dialect != expected:
        print(
            f"ERROR: expected {expected} database, found {dialect}.",
            file=sys.stderr,
        )
        return 2

    if dialect == "postgresql" and url.drivername != "postgresql+psycopg":
        print(
            "ERROR: PostgreSQL QA requires the postgresql+psycopg driver.",
            file=sys.stderr,
        )
        return 2

    if dialect == "sqlite" and url.drivername not in {"sqlite", "sqlite+pysqlite"}:
        print("ERROR: unsupported SQLite driver.", file=sys.stderr)
        return 2

    print(f"PASS: Python {sys.version_info.major}.{sys.version_info.minor}.")
    print(f"PASS: DATABASE_URL uses the expected {dialect} dialect.")
    print("PASS: test environment prerequisites are satisfied.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
