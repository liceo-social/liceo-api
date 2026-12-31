import pytest
from datetime import datetime

from liceo.people.domain import entities, vo, commands
from . import fixtures


@pytest.fixture(scope="function")
def person() -> entities.Person:
    return entities.Person.create(
        commands.CreatePersonCommand(
            id=vo.PersonId("person-id"),
            name="John",
            surname="Perez Doe",
            alias="reckless",
            birthdate=datetime.fromisocalendar(1980, 1, 1),
            sex=vo.Sex.MALE,
            genre=vo.Genre.HETERO,
            main_id=fixtures.create_main_id(),
            emergency_contact=fixtures.create_emergency_contact(),
            responsible=vo.UserId(id="responsible-id"),
            is_responsible_from_projects=True,
            created_by=vo.UserId(id="user-id"),
            projects=[vo.ProjectId(id="project_id")],
            enrolled_at=datetime.now(),
        )
    )
