from fastapi.testclient import TestClient


def test_auth_successfully(unauthorized_client: TestClient):
    response = unauthorized_client.post(
        "/v1/auth",
        json={"username": "john.doe@liceo.social", "password": "superpassword"},
    )
    assert response.status_code == 200
    assert ["access_token", "token_type"] == list(response.json().keys())
