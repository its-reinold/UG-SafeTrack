"""Real PostgreSQL integration checks; skipped for SQLite unit-test runs."""

from __future__ import annotations

import pytest
from sqlalchemy import text

from app.db.session import engine


@pytest.mark.postgres
def test_database_engine_connects_to_postgresql_service() -> None:
    assert engine.dialect.name == "postgresql"

    with engine.connect() as connection:
        assert connection.execute(text("SELECT 1")).scalar_one() == 1
        version = int(connection.execute(text("SHOW server_version_num")).scalar_one())

    assert 170000 <= version < 180000, (
        f"Expected PostgreSQL 17, received server_version_num={version}."
    )


@pytest.mark.postgres
def test_database_transactions_rollback_real_postgresql_changes() -> None:
    with engine.connect() as connection:
        transaction = connection.begin()
        try:
            connection.execute(
                text(
                    "CREATE TEMPORARY TABLE gpt02_transaction_probe "
                    "(probe_id INTEGER PRIMARY KEY, probe_value TEXT NOT NULL)"
                )
            )
            connection.execute(
                text(
                    "INSERT INTO gpt02_transaction_probe (probe_id, probe_value) "
                    "VALUES (1, 'synthetic-transaction-value')"
                )
            )
            inserted = connection.execute(
                text("SELECT COUNT(*) FROM gpt02_transaction_probe")
            ).scalar_one()
            assert inserted == 1
        finally:
            transaction.rollback()

        table_after_rollback = connection.execute(
            text("SELECT to_regclass('pg_temp.gpt02_transaction_probe')")
        ).scalar_one_or_none()

    assert table_after_rollback is None


@pytest.mark.postgres
def test_stage0_database_does_not_contain_business_tables() -> None:
    business_tables = (
        "roles",
        "users",
        "personnel",
        "tags",
        "mine_sites",
        "zones",
        "checkpoints",
        "access_events",
        "tracking_events",
        "incidents",
        "incident_personnel",
        "audit_logs",
    )

    with engine.connect() as connection:
        result = connection.execute(
            text(
                "SELECT table_name FROM information_schema.tables "
                "WHERE table_schema = 'public' AND table_name IN "
                "('roles', 'users', 'personnel', 'tags', 'mine_sites', 'zones', "
                "'checkpoints', 'access_events', 'tracking_events', 'incidents', "
                "'incident_personnel', 'audit_logs')"
            )
        )
        existing = result.scalars().all()

    assert set(existing).isdisjoint(business_tables)
