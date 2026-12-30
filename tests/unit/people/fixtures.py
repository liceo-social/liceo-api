from datetime import datetime

import pytest

from liceo.people.domain import entities, errors, vo, commands


def create_main_id():
    return vo.Identification(
        type="national", value="000000000Z", expiration_date=datetime(2028, 1, 1)
    )


def create_emergency_contact():
    return vo.Contact(
        id=vo.ContactId("contact-id"),
        person_id=None,
        name=None,
        is_emergency=True,
        type=vo.ContactType.MOBILE,
        value="0000000",
        notes="Call from 17h ownwards",
        relationship=vo.ContactRelationship.OWN,
        created_by=vo.UserId("user-id"),
        created_at=datetime.now(),
    )


def create_a_person():
    return entities.Person.create(
        commands.CreatePersonCommand(
            id=vo.PersonId("person-id"),
            name="John",
            surname="Perez Doe",
            alias="reckless",
            birthdate=datetime.fromisocalendar(1980, 1, 1),
            sex=vo.Sex.MALE,
            genre=vo.Genre.HETERO,
            main_id=create_main_id(),
            emergency_contact=create_emergency_contact(),
            responsible=vo.UserId(id="responsible-id"),
            is_responsible_from_projects=True,
            created_by=vo.UserId(id="user-id"),
            projects=[vo.ProjectId(id="project_id")],
            enrolled_at=datetime.now(),
        )
    )
