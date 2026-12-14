from fastapi.testclient import TestClient
from fixtures import Faker


def test_list_projects(client: TestClient):
    response = client.get("/v1/projects")
    assert response.status_code == 200
    assert ["data", "total"] == list(response.json().keys())


def test_create_project_successfully(client: TestClient):
    response = client.post(
        "/v1/projects",
        json={
            "name": Faker.random_project_name(),
            "description": "This is a new project",
        },
    )
    json = response.json()
    assert response.status_code == 200
    assert json["id"]
    assert json["version"]
    assert json["name"]
    assert json["description"]


def test_create_project_fails_because_same_name(client: TestClient):
    same_name = Faker.random_project_name()

    success = client.post(
        "/v1/projects",
        json={"name": same_name, "description": "This is a new project"},
    )

    assert success.status_code == 200

    failure = client.post(
        "/v1/projects",
        json={"name": same_name, "description": "This is a new project"},
    )

    assert failure.status_code == 409


def test_add_coordinator(client: TestClient):
    pass


def test_remove_coordinator(client: TestClient):
    pass


def test_add_member(client: TestClient):
    pass


def test_remove_member(client: TestClient):
    pass
