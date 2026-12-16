import pytest
from sqlalchemy.exc import SQLAlchemyError

from app.db.health import check_database_connection
from tests.api_client import request_api


class _FakeConnection:
    def __init__(self) -> None:
        self.executed_statement: str | None = None

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback) -> None:
        return None

    def execute(self, statement) -> None:
        self.executed_statement = str(statement)


class _FakeEngine:
    def __init__(self, connection: _FakeConnection) -> None:
        self.connection = connection

    def connect(self) -> _FakeConnection:
        return self.connection


@pytest.mark.integration
def test_readiness_executes_database_probe_and_returns_ready() -> None:
    response = request_api("GET", "/ready")

    assert response.status_code == 200
    assert response.json() == {
        "status": "ready",
        "dependencies": {"database": "ok"},
    }


def test_readiness_returns_503_without_leaking_database_details(
    monkeypatch: pytest.MonkeyPatch,
    caplog: pytest.LogCaptureFixture,
) -> None:
    private_detail = "synthetic private connection detail"

    def fail_database_check() -> None:
        raise SQLAlchemyError(private_detail)

    monkeypatch.setattr("app.main.check_database_connection", fail_database_check)

    response = request_api("GET", "/ready")

    assert response.status_code == 503
    assert response.json() == {
        "detail": {
            "code": "DATABASE_UNAVAILABLE",
            "message": "Database is not ready.",
        }
    }
    assert private_detail not in response.text
    assert private_detail not in caplog.text


def test_database_probe_executes_only_select_one(monkeypatch: pytest.MonkeyPatch) -> None:
    fake_connection = _FakeConnection()
    fake_engine = _FakeEngine(fake_connection)
    monkeypatch.setattr("app.db.health.engine", fake_engine)

    check_database_connection()

    assert fake_connection.executed_statement is not None
    assert " ".join(fake_connection.executed_statement.upper().split()) == "SELECT 1"
