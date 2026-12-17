"""Validate Python, configured database dialect, and PostgreSQL major version."""

from __future__ import annotations

import argparse
import os
import sys

from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url


def main() -> int:
    """Check Python 3.12 and the actual configured database server."""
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

    if dialect == "postgresql":
        if url.drivername != "postgresql+psycopg":
            print(
                "ERROR: PostgreSQL QA requires the postgresql+psycopg driver.",
                file=sys.stderr,
            )
            return 2
        engine = create_engine(raw_database_url, pool_pre_ping=True)
        try:
            with engine.connect() as connection:
                server_version = str(
                    connection.execute(text("SHOW server_version")).scalar_one()
                )
                server_version_num = int(
                    connection.execute(text("SHOW server_version_num")).scalar_one()
                )
        except Exception:
            print(
                "ERROR: PostgreSQL connection/version verification failed; "
                "connection details are suppressed.",
                file=sys.stderr,
            )
            return 2
        finally:
            engine.dispose()

        if not 170000 <= server_version_num < 180000:
            print(
                "ERROR: PostgreSQL major version 17 is required; "
                f"server_version={server_version}, server_version_num={server_version_num}.",
                file=sys.stderr,
            )
            return 2
        print(
            "PASS: PostgreSQL server version "
            f"{server_version} (server_version_num={server_version_num}); major 17 verified."
        )
    elif url.drivername not in {"sqlite", "sqlite+pysqlite"}:
        print("ERROR: unsupported SQLite driver.", file=sys.stderr)
        return 2

    print(f"PASS: Python {sys.version_info.major}.{sys.version_info.minor}.")
    print(f"PASS: DATABASE_URL uses the expected {dialect} dialect.")
    print("PASS: test environment prerequisites are satisfied.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
