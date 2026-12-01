import pytest
from fastapi.testclient import TestClient

from liceo.infra.api import init


@pytest.fixture(scope="session")
def tested_app():
    return init()


@pytest.fixture(scope="session")
def client(tested_app) -> TestClient:
    source_client = TestClient(tested_app)
    response = source_client.post(
        "/v1/auth",
        json={"username": "john.doe@liceo.social", "password": "superpassword"},
    )
    return TestClient(
        app=tested_app,
        headers={"Authorization": f"Bearer {response.json()["access_token"]}"},
    )


@pytest.fixture(scope="session")
def unauthorized_client(tested_app) -> TestClient:
    return TestClient(tested_app)
