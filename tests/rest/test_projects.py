from fastapi.testclient import TestClient


def test_list_projects(client: TestClient):
    response = client.get("/v1/projects")
    assert response.status_code == 200
    assert ["data", "total"] == list(response.json().keys())


def test_create_project_successfully(client: TestClient):
    response = client.post(
        "/v1/projects",
        json={"name": "New Project", "description": "This is a new project"},
    )
    json = response.json()
    assert response.status_code == 200
    assert json["id"]
    assert json["version"]
    assert json["name"]
    assert json["description"]


def test_add_coordinator(client: TestClient):
    pass


def test_remove_coordinator(client: TestClient):
    pass


def test_add_member(client: TestClient):
    pass


def test_remove_member(client: TestClient):
    pass
