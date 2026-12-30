from datetime import datetime

import pytest

from liceo.people.application.service import (
    AddContactInput,
    ChangeEmergencyContactInput,
    CreatePersonInput,
    DeleteContactInput,
    GetContactInput,
    PersonService,
    UpdateContactInput,
)
from liceo.people.domain import errors, vo, commands

from .conftest import ProjectFixture


def get_person_input(project: ProjectFixture) -> CreatePersonInput:
    return CreatePersonInput(
        name="Bruce",
        surname="Dickinson",
        alias="Bruce",
        birthdate=datetime.now(),
        sex=vo.Sex.MALE,
        genre=vo.Genre.HETERO,
        emergency_contact_name="Lena",
        emergency_contact_type="EMAIL",
        emergency_contact_value="lena.dickinson@liceo.social",
        emergency_contact_relationship="FAMILY",
        emergency_contact_notes="sister",
        official_id_type="DNI",
        official_id_expiration_date=datetime.now(),
        official_id_value="national-id",
        created_by=project.created_by,
        responsible=project.created_by,
        projects=[project.id],
        enrolled_at=datetime.now(),
    )


def test_get_person_contacts(
    project_fixture: ProjectFixture, person_service: PersonService, admin_user_id: str
):
    saved = person_service.save_person(get_person_input(project_fixture))
    contacts = person_service.get_person_contacts(saved.id)

    assert len(contacts) == 1


def test_add_person_contact(
    project_fixture: ProjectFixture, person_service: PersonService, admin_user_id: str
):
    saved = person_service.save_person(get_person_input(project_fixture))
    contacts = person_service.get_person_contacts(saved.id)

    assert len(contacts) == 1

    saved_contact_id = person_service.add_person_contact(
        AddContactInput(
            person_id=saved.id.id,
            added_by=admin_user_id,
            name="Another Contact",
            type=vo.ContactType.SOCIAL,
            relationship=vo.ContactRelationship.FRIEND,
            value="@social",
            is_emergency=False,
            notes="",
        )
    )

    reloaded = person_service.load_person(saved.id)

    assert len(reloaded.contacts) == 2
    assert saved_contact_id in [contact.id for contact in reloaded.contacts]
    assert reloaded._version == 3
    assert reloaded.emergency_contact.id == saved.emergency_contact.id


def test_add_new_person_contact_as_emergency(
    project_fixture: ProjectFixture, person_service: PersonService, admin_user_id: str
):
    saved = person_service.save_person(get_person_input(project_fixture))
    contacts = person_service.get_person_contacts(saved.id)

    assert len(contacts) == 1

    previous_emergency_contact_id = saved.emergency_contact.id
    next_emergency_contact_id = person_service.add_person_contact(
        AddContactInput(
            person_id=saved.id.id,
            added_by=admin_user_id,
            name="Another Contact",
            type=vo.ContactType.SOCIAL,
            relationship=vo.ContactRelationship.FRIEND,
            value="@social",
            is_emergency=True,
            notes="",
        )
    )

    reloaded = person_service.load_person(saved.id)

    assert reloaded._find_contact_by_id(next_emergency_contact_id).is_emergency
    assert reloaded.emergency_contact.id == next_emergency_contact_id
    assert (
        reloaded._find_contact_by_id(previous_emergency_contact_id).is_emergency
        == False
    )
    assert reloaded._version == 4


def test_delete_person_contact(
    project_fixture: ProjectFixture, person_service: PersonService, admin_user_id: str
):
    saved = person_service.save_person(get_person_input(project_fixture))
    contacts = person_service.get_person_contacts(saved.id)

    assert len(contacts) == 1

    saved_contact_id = person_service.add_person_contact(
        AddContactInput(
            person_id=saved.id.id,
            added_by=admin_user_id,
            name="Another Contact",
            type=vo.ContactType.SOCIAL,
            relationship=vo.ContactRelationship.FRIEND,
            value="@social",
            is_emergency=False,
            notes="",
        )
    )

    reloaded = person_service.load_person(saved.id)

    assert len(reloaded.contacts) == 2

    deleted_contact_id = person_service.delete_person_contact(
        DeleteContactInput(
            person_id=saved.id,
            contact_id=saved_contact_id,
            deleted_by=vo.UserId(admin_user_id),
        )
    )

    assert deleted_contact_id == saved_contact_id

    reloaded = person_service.load_person(saved.id)

    assert len(reloaded.contacts) == 1
    assert deleted_contact_id not in [contact.id for contact in reloaded.contacts]


def test_delete_person_contact_fails_because_cant_delete_when_there_is_only_one_contact(
    project_fixture: ProjectFixture, person_service: PersonService, admin_user_id: str
):
    with pytest.raises(errors.ThereMustBeAtLeastOneContact):
        saved = person_service.save_person(get_person_input(project_fixture))
        person_service.delete_person_contact(
            DeleteContactInput(
                person_id=saved.id,
                contact_id=saved.emergency_contact.id,
                deleted_by=vo.UserId(admin_user_id),
            )
        )


def test_delete_person_contact_fails_because_cant_delete_emergency_contact(
    project_fixture: ProjectFixture, person_service: PersonService, admin_user_id: str
):
    with pytest.raises(errors.CantDeleteEmergencyContact):
        saved = person_service.save_person(get_person_input(project_fixture))
        person_service.add_person_contact(
            AddContactInput(
                person_id=saved.id.id,
                added_by=admin_user_id,
                name="Another Contact",
                type=vo.ContactType.SOCIAL,
                relationship=vo.ContactRelationship.FRIEND,
                value="@social",
                is_emergency=False,
                notes="",
            )
        )
        person_service.delete_person_contact(
            DeleteContactInput(
                person_id=saved.id,
                contact_id=saved.emergency_contact.id,
                deleted_by=vo.UserId(admin_user_id),
            )
        )


def test_update_person_contact(
    project_fixture: ProjectFixture, person_service: PersonService, admin_user_id: str
):
    saved = person_service.save_person(get_person_input(project_fixture))

    person_service.update_person_contact(
        UpdateContactInput(
            person_id=saved.id.id,
            contact_id=saved.emergency_contact.id.id,
            updated_by=admin_user_id,
            name=saved.emergency_contact.name,
            type=saved.emergency_contact.type,
            is_emergency=saved.emergency_contact.is_emergency,
            relationship=saved.emergency_contact.relationship,
            value="another_value",
            notes="other notes",
        )
    )

    reloaded = person_service.load_person(saved.id)

    assert reloaded.emergency_contact.value == "another_value"
    assert reloaded.emergency_contact.notes == "other notes"


def test_update_an_existent_contact_as_emergency(
    project_fixture: ProjectFixture, person_service: PersonService, admin_user_id: str
):
    saved = person_service.save_person(get_person_input(project_fixture))

    # initial emergency contact
    initial_emergency_contact_id = saved.emergency_contact.id

    # adding contact
    added_contact_id = person_service.add_person_contact(
        AddContactInput(
            person_id=saved.id.id,
            added_by=admin_user_id,
            name="Another Contact",
            type=vo.ContactType.SOCIAL,
            relationship=vo.ContactRelationship.FRIEND,
            value="@social",
            is_emergency=False,
            notes="",
        )
    )

    # checking contact has been added
    reloaded = person_service.load_person(saved.id)
    assert len(reloaded.contacts) == 2

    # updating contact as emergency
    non_emergency_contact = reloaded._find_contact_by_id(added_contact_id)
    person_service.update_person_contact(
        UpdateContactInput(
            person_id=saved.id.id,
            contact_id=non_emergency_contact.id.id,
            updated_by=admin_user_id,
            name=non_emergency_contact.name,
            type=non_emergency_contact.type,
            is_emergency=True,  # <--- NOW IS EMERGENCY
            relationship=non_emergency_contact.relationship,
            value="another_value",
            notes="other notes",
        )
    )

    # checking we still have same number of contacts
    reloaded = person_service.load_person(saved.id)
    assert len(reloaded.contacts) == 2

    # checking emergency contact has changed
    assert reloaded.emergency_contact.id == added_contact_id
    assert (
        reloaded._find_contact_by_id(initial_emergency_contact_id).is_emergency == False
    )


def test_change_emergency_contact_successfully(
    project_fixture: ProjectFixture, person_service: PersonService, admin_user_id: str
):
    saved = person_service.save_person(get_person_input(project_fixture))
    contacts = person_service.get_person_contacts(saved.id)
    initial_contact = saved.emergency_contact

    assert len(contacts) == 1

    saved_contact_id = person_service.add_person_contact(
        AddContactInput(
            person_id=saved.id.id,
            added_by=admin_user_id,
            name="Another Contact",
            type=vo.ContactType.SOCIAL,
            relationship=vo.ContactRelationship.FRIEND,
            value="@social",
            is_emergency=False,
            notes="",
        )
    )

    reloaded = person_service.load_person(saved.id)

    # until this point the emergency contact is the one provided at creation
    assert len(reloaded.contacts) == 2
    assert reloaded.emergency_contact.id == initial_contact.id

    # we changed the emergency contact
    person_service.change_person_emergency_contact(
        ChangeEmergencyContactInput(
            reloaded.id, saved_contact_id, vo.UserId(admin_user_id)
        )
    )

    reloaded = person_service.load_person(saved.id)

    # checking emergency contact has changed
    assert len(reloaded.contacts) == 2
    assert reloaded.emergency_contact.id == saved_contact_id

    # and previous contact is not emergency contact anymore
    assert reloaded._find_contact_by_id(initial_contact.id).is_emergency == False


def test_show_person_contact(
    project_fixture: ProjectFixture, person_service: PersonService
):
    saved = person_service.save_person(get_person_input(project_fixture))
    contact = person_service.get_person_contact(
        GetContactInput(saved.id, saved.emergency_contact.id)
    )

    assert contact
    assert contact.id == saved.emergency_contact.id


def test_show_person_contact_fails_wrong_person_id(
    project_fixture: ProjectFixture, person_service: PersonService
):
    with pytest.raises(errors.ContactNotFound):
        saved = person_service.save_person(get_person_input(project_fixture))
        person_service.get_person_contact(
            GetContactInput(
                person_id=vo.PersonId("wrong-id"), contact_id=saved.emergency_contact.id
            )
        )


def test_show_person_contact_fails_wrong_contact_id(
    project_fixture: ProjectFixture, person_service: PersonService
):
    with pytest.raises(errors.ContactNotFound):
        saved = person_service.save_person(get_person_input(project_fixture))
        person_service.get_person_contact(
            GetContactInput(saved.id, vo.ContactId("wrong-id"))
        )
