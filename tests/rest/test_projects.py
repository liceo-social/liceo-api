from fastapi.testclient import TestClient


def test_list_projects(client: TestClient):
    response = client.get("/v1/projects")
    assert response.status_code == 200
    assert ["data", "total"] == list(response.json().keys())


def test_create_project_successfully(client: TestClient):
    pass
