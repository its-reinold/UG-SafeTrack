from collections.abc import Generator

from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.main import app
from tests.api_client import request_api


class BrokenSession:
    """Session test double that fails on the readiness query."""

    def execute(self, statement: object) -> None:
        raise SQLAlchemyError("synthetic database secret must not be returned")

    def close(self) -> None:
        return None


def test_readiness_executes_database_query_and_returns_ready() -> None:
    response = request_api("GET", "/ready")

    assert response.status_code == 200
    assert response.json() == {
        "status": "ready",
        "dependencies": {"database": "ok"},
    }


def test_readiness_maps_database_failure_to_safe_503() -> None:
    def broken_database() -> Generator[Session, None, None]:
        yield BrokenSession()  # type: ignore[misc]

    app.dependency_overrides[get_db] = broken_database
    try:
        response = request_api("GET", "/ready")
    finally:
        app.dependency_overrides.pop(get_db, None)

    assert response.status_code == 503
    assert response.json()["error"]["code"] == "DATABASE_UNAVAILABLE"
    assert response.json()["error"]["message"] == "Database is not ready."
    assert "synthetic database secret" not in response.text
