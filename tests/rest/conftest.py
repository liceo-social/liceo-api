import pytest
from collections.abc import Generator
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
