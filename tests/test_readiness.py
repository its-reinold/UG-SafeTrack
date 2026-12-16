import pytest
from sqlalchemy.exc import SQLAlchemyError

from tests.api_client import request_api


def test_readiness_executes_database_probe_and_returns_ready() -> None:
    response = request_api("GET", "/ready")

    assert response.status_code == 200
    assert response.json() == {
        "status": "ready",
        "dependencies": {"database": "ok"},
    }


def test_readiness_returns_503_without_leaking_database_details(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def fail_database_check() -> None:
        raise SQLAlchemyError("synthetic connection detail must not be exposed")

    monkeypatch.setattr("app.main.check_database_connection", fail_database_check)
    response = request_api("GET", "/ready")

    assert response.status_code == 503
    assert response.json() == {
        "detail": {
            "code": "DATABASE_UNAVAILABLE",
            "message": "Database is not ready.",
        }
    }
    assert "synthetic connection detail" not in response.text
