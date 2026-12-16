from tests.api_client import request_api


def test_health_returns_http_200_and_ok_status() -> None:
    response = request_api("GET", "/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
