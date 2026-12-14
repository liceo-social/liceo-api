from fastapi.testclient import TestClient
from fixtures import Faker


def test_list_people(client: TestClient):
    response = client.get("/v1/people")
    assert response.status_code == 200
    assert ["data", "total"] == list(response.json().keys())


def test_create_person_successfully(client: TestClient, project_id: str, admin_id: str):
    response = client.post(
        "/v1/people",
        json={
            "name": Faker.random_person_name(),
            "surname": "string",
            "alias": "string",
            "birthdate": "2026-12-09T15:04:38.511Z",
            "sex": "MALE",
            "genre": "HETERO",
            "official_id": {
                "type": "NATIONAL_ID",
                "value": "string",
                "expiration_date": "2026-12-09T15:04:38.511Z",
            },
            "emergency_contact": {
                "type": "PHONE",
                "value": "string",
                "relationship": "FAMILY",
                "name": "string",
                "notes": "string",
            },
            "projects": [project_id],
            "responsible": admin_id,
            "enrolled_at": "2026-12-09T15:04:38.511Z",
        },
    )
    assert response.status_code == 200
    json = response.json()
    assert json["id"]
    assert json["version"] > 0
    assert json["details"]["name"]
    assert json["details"]["surname"]
    assert json["emergency_contact"]
    assert json["main_id"]
