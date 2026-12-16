"""Additional health/readiness failure tests and real configured DB probes."""

from __future__ import annotations

from collections.abc import Generator

from sqlalchemy import text
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import Session

from app.db.session import SessionLocal, get_db
from app.main import app
from tests.api_client import request_api


class ConnectionFailureSession:
    """Session double that raises a realistic SQLAlchemy connection error."""

    def __init__(self, secret_marker: str) -> None:
        self.secret_marker = secret_marker

    def execute(self, statement: object) -> None:
        raise OperationalError(
            "SELECT 1",
            {},
            OSError(self.secret_marker),
        )

    def close(self) -> None:
        return None


def test_health_liveness_does_not_request_a_database_session() -> None:
    def forbidden_database_dependency() -> Generator[Session, None, None]:
        raise AssertionError("GET /health must not depend on the database")
        yield  # pragma: no cover - makes the callable a generator dependency

    app.dependency_overrides[get_db] = forbidden_database_dependency
    try:
        response = request_api("GET", "/health")
    finally:
        app.dependency_overrides.pop(get_db, None)

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_readiness_maps_operational_connection_failure_to_safe_503() -> None:
    secret_marker = "synthetic-postgres-connection-secret"

    def broken_database() -> Generator[Session, None, None]:
        yield ConnectionFailureSession(secret_marker)  # type: ignore[misc]

    app.dependency_overrides[get_db] = broken_database
    try:
        response = request_api("GET", "/ready")
    finally:
        app.dependency_overrides.pop(get_db, None)

    assert response.status_code == 503
    assert response.json()["error"]["code"] == "DATABASE_UNAVAILABLE"
    assert response.json()["error"]["message"] == "Database is not ready."
    assert secret_marker not in response.text


def test_configured_database_session_executes_a_real_query() -> None:
    with SessionLocal() as session:
        result = session.execute(text("SELECT 1")).scalar_one()

    assert result == 1


def test_application_lifespan_startup_and_shutdown_completes() -> None:
    import asyncio

    async def exercise_lifespan() -> None:
        async with app.router.lifespan_context(app):
            assert app.router is not None

    asyncio.run(exercise_lifespan())
