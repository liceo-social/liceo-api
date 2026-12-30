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


def test_add_emergency_contact_successfully():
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

    initial_emergency_contact_id = person.emergency_contact.id.id

    person.add_contact(
        commands.AddContactCommand(
            id=vo.ContactId("contact-id-2"),
            name="another-contact",
            type=vo.ContactType.SOCIAL,
            relationship=vo.ContactRelationship.FRIEND,
            value="@friend",
            notes="notes",
            is_emergency=True,
            added_by=vo.UserId("admin"),
        )
    )

    assert len(person.contacts) == 2
    assert person._version == 4
    assert person.emergency_contact.id.id != initial_emergency_contact_id
    assert person.emergency_contact.id.id == "contact-id-2"


def test_delete_contact_successfully():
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

    initial_emergency_contact_id = person.emergency_contact.id.id

    person.add_contact(
        commands.AddContactCommand(
            id=vo.ContactId("contact-id-2"),
            name="another-contact",
            type=vo.ContactType.SOCIAL,
            relationship=vo.ContactRelationship.FRIEND,
            value="@friend",
            notes="notes",
            is_emergency=False,
            added_by=vo.UserId("admin"),
        )
    )

    assert len(person.contacts) == 2
    assert person._version == 3
    assert person.emergency_contact.id.id == initial_emergency_contact_id


def test_delete_contact_fails_because_only_one_contact():
    with pytest.raises(errors.ThereMustBeAtLeastOneContact):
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

        person.delete_contact(
            commands.DeleteContactCommand(
                contact_id=person.emergency_contact.id,
                deleted_by=vo.UserId(id="user-id"),
            )
        )


def test_delete_contact_fails_because_trying_to_delete_emergency_contact():
    with pytest.raises(errors.CantDeleteEmergencyContact):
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

        person.add_contact(
            commands.AddContactCommand(
                id=vo.ContactId("contact-id-2"),
                name="another-contact",
                type=vo.ContactType.SOCIAL,
                relationship=vo.ContactRelationship.FRIEND,
                value="@friend",
                notes="notes",
                is_emergency=False,
                added_by=vo.UserId("admin"),
            )
        )

        person.delete_contact(
            commands.DeleteContactCommand(
                contact_id=person.emergency_contact.id,
                deleted_by=vo.UserId(id="user-id"),
            )
        )


def test_change_emergency_contact_successfully():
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

    # getting ids to use later in asserts
    initial_emergency_contact = person.emergency_contact
    latest_contact_id = vo.ContactId("contact-id-2")

    person.add_contact(
        commands.AddContactCommand(
            id=latest_contact_id,
            name="another-contact",
            type=vo.ContactType.SOCIAL,
            relationship=vo.ContactRelationship.FRIEND,
            value="@friend",
            notes="notes",
            is_emergency=False,
            added_by=vo.UserId("admin"),
        )
    )

    # although we've added a new contact, emergency contact remains the same
    assert person.emergency_contact.id == initial_emergency_contact.id

    # changing emergency contact
    person = person.change_emergency_contact(
        commands.ChangeEmergencyContactCommand(
            changed_by=vo.UserId("admin"), new_emergency_contact=latest_contact_id
        )
    )

    # new events have been added
    assert person._version == 4

    # and emergency contact has changed
    assert person.emergency_contact.id == latest_contact_id
    assert person.emergency_contact.is_emergency
    assert initial_emergency_contact.is_emergency == False


def test_add_nationality_successfully():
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

    person.add_nationality(
        commands.AddNationalityCommand(
            added_by=vo.UserId("user"),
            id=vo.NationalityId("nationality-id"),
            country_code="es",
            country_name="spain",
            type="BIRTH",
            use_birth_date=True,
            start_at=None,
            ends_at=datetime.now(),
        )
    )

    assert len(person.nationalities) == 1
    assert len(person._events) == 3


def test_update_nationality_successfully():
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

    person.add_nationality(
        commands.AddNationalityCommand(
            added_by=vo.UserId("user"),
            id=vo.NationalityId("nationality-id"),
            country_code="es",
            country_name="spain",
            type="BIRTH",
            use_birth_date=True,
            start_at=None,
            ends_at=datetime.now(),
        )
    )

    person.update_nationality(
        commands.UpdateNationalityCommand(
            updated_by=vo.UserId("user"),
            id=vo.NationalityId("nationality-id"),
            country_code="es",
            country_name="spain",
            type="BIRTH",
            use_birth_date=True,
            start_at=None,
            ends_at=datetime.now(),
        )
    )

    assert len(person.nationalities) == 1
    assert len(person._events) == 4
