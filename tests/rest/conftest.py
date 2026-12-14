import pytest
from collections.abc import Generator
from fixtures import Faker
from fastapi import FastAPI
from fastapi.testclient import TestClient

from liceo.infra.api import init


@pytest.fixture(scope="session")
def tested_app() -> FastAPI:
    return init()


@pytest.fixture(scope="session")
def client(tested_app) -> Generator[TestClient, None, None]:
    with TestClient(tested_app) as source_client:
        response = source_client.post(
            "/v1/auth",
            json={"username": "john.doe@liceo.social", "password": "superpassword"},
        )
        source_client.headers = {
            "Authorization": f"Bearer {response.json()["access_token"]}"
        }
        yield source_client


@pytest.fixture(scope="session")
def unauthorized_client(tested_app) -> Generator[TestClient, None, None]:
    with TestClient(tested_app) as client:
        yield client


@pytest.fixture(scope="session")
def project_id(client: TestClient) -> str:
    response = client.post(
        "/v1/projects",
        json={
            "name": Faker.random_project_name(),
            "description": "This is a new project",
        },
    )

    return response.json()["id"]


@pytest.fixture(scope="session")
def admin_id(client: TestClient) -> str:
    response = client.get("/v1/users/profile")
    json = response.json()
    return json["id"]
