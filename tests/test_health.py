from tests.api_client import request_api


def test_health_returns_http_200_and_unchanged_liveness_payload() -> None:
    response = request_api("GET", "/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
    assert response.headers["x-request-id"]


def test_valid_client_request_id_is_preserved() -> None:
    response = request_api(
        "GET",
        "/health",
        headers={"X-Request-ID": "client-request-123"},
    )

    assert response.status_code == 200
    assert response.headers["x-request-id"] == "client-request-123"


def test_invalid_client_request_id_is_replaced() -> None:
    response = request_api(
        "GET",
        "/health",
        headers={"X-Request-ID": "invalid id\nvalue"},
    )

    request_id = response.headers["x-request-id"]
    assert response.status_code == 200
    assert request_id != "invalid id\nvalue"
    assert request_id.isalnum()
