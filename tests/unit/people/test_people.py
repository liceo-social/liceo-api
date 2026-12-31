from datetime import datetime

import pytest

from liceo.infra.domain.error import ValidationError
from liceo.people.domain import entities, vo, commands, errors
from . import fixtures


def test_create_a_new_person_successfully():
    person = entities.Person.create(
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

    assert person._version == 2
    assert person.emergency_contact
    assert person.basic_details.responsible.id
    assert person.enrollment.enrolled_at
    assert person.enrollment.enrolled_by == person.created_by
    assert person.main_id


def test_create_fails_because_missing_projects():
    with pytest.raises(ValidationError):
        entities.Person.create(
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
                projects=[],
                enrolled_at=datetime.now(),
            )
        )


def test_create_fails_because_missing_responsible():
    with pytest.raises(ValidationError):
        entities.Person.create(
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
                responsible=None,
                is_responsible_from_projects=False,
                created_by=vo.UserId(id="user-id"),
                projects=[vo.ProjectId(id="project")],
                enrolled_at=datetime.now(),
            )
        )


def test_create_fails_because_responsible_is_not_from_projects():
    with pytest.raises(ValidationError):
        entities.Person.create(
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
                responsible=vo.UserId(id="responsible"),
                is_responsible_from_projects=False,
                created_by=vo.UserId(id="user-id"),
                projects=[vo.ProjectId(id="project")],
                enrolled_at=datetime.now(),
            )
        )


def test_create_fails_because_missing_enrollment_date():
    with pytest.raises(TypeError):
        entities.Person.create(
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
            )
        )


def test_update_basic_details_succeeds():
    person = fixtures.create_a_person().update_basic_details(
        commands.UpdateBasicDetailsCommand(
            name="Name",
            surname="Surname",
            alias="alias",
            birthdate=datetime.now(),
            sex=vo.Sex.FEMALE,
            genre=vo.Genre.HETERO,
            responsible=vo.UserId("id2"),
            updated_by=vo.UserId("updater"),
        )
    )

    assert person
    assert person.basic_details.responsible.id.id == "id2"
    assert len(person._events) == 3
