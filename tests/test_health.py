from tests.api_client import request_api


def test_health_returns_http_200_and_ok_status() -> None:
    response = request_api("GET", "/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_health_remains_available_when_database_probe_would_fail(monkeypatch) -> None:
    def fail_if_called() -> None:
        raise AssertionError("liveness must not call the database readiness probe")

    monkeypatch.setattr("app.main.check_database_connection", fail_if_called)

    response = request_api("GET", "/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
