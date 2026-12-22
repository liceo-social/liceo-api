from datetime import datetime
from pathlib import Path

import pytest

from liceo.infra.domain.vo import Pagination
from liceo.people.application import dtos
from liceo.people.application.service import (
    AddContactInput,
    ChangePersonPhotoInput,
    CreatePersonInput,
    DeleteContactInput,
    PersonService,
    UpdateBasicDetailsInput,
    UpdateContactInput,
)
from liceo.people.domain import errors, vo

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


def test_save_person_successfully(
    project_fixture: ProjectFixture, person_service: PersonService
):
    saved_person = person_service.save_person(get_person_input(project_fixture))

    assert len(saved_person._events) == 2

    reloaded = person_service.load_person(saved_person.id)

    # identity
    assert reloaded
    assert reloaded.id.id
    assert reloaded.basic_details.responsible.id
    assert reloaded.created_by.id
    # basic details
    assert reloaded.basic_details.name
    assert reloaded.basic_details.surname
    assert reloaded.basic_details.sex
    assert reloaded.basic_details.birthdate
    assert reloaded.basic_details.genre
    assert reloaded.basic_details.responsible
    assert reloaded.basic_details.responsible.id.id
    assert reloaded.basic_details.responsible.full_name
    # emergency contact
    assert reloaded.emergency_contact.type
    assert reloaded.emergency_contact.relationship
    assert reloaded.emergency_contact.notes
    assert reloaded.emergency_contact.name == saved_person.emergency_contact.name
    # contacts
    assert len(reloaded.contacts) == 1
    assert reloaded.contacts[0].id == reloaded.emergency_contact.id
    # enrollment
    assert reloaded.enrollment.enrolled_at
    assert reloaded.enrollment.enrolled_by == saved_person.created_by
    # relationships
    assert len(reloaded.projects) == 1


def test_filter_people_by_name(
    project_fixture: ProjectFixture, person_service: PersonService
):
    saved_person = person_service.save_person(get_person_input(project_fixture))
    empty_paged = person_service.filter_people(
        dtos.FilterPeopleDTO(name="No name", pagination=Pagination())
    )

    assert empty_paged.total == 0

    non_empty_paged = person_service.filter_people(
        dtos.FilterPeopleDTO(name=saved_person.basic_details.name)
    )

    assert non_empty_paged.total == 1


def test_filter_people_by_surname(
    project_fixture: ProjectFixture, person_service: PersonService
):
    input = get_person_input(project_fixture)
    saved = person_service.save_person(input)
    empty = person_service.filter_people(dtos.FilterPeopleDTO(surname="othersurname"))

    assert empty.total == 0

    non_empty = person_service.filter_people(
        dtos.FilterPeopleDTO(surname=saved.basic_details.surname)
    )

    assert non_empty.total == 1


def test_filter_people_by_alias(
    project_fixture: ProjectFixture, person_service: PersonService
):
    input = get_person_input(project_fixture)
    saved = person_service.save_person(input)
    empty = person_service.filter_people(dtos.FilterPeopleDTO(alias="otheralias"))

    assert empty.total == 0

    non_empty = person_service.filter_people(
        dtos.FilterPeopleDTO(alias=saved.basic_details.alias)
    )

    assert non_empty.total == 1


def test_filter_people_by_sex(
    project_fixture: ProjectFixture, person_service: PersonService
):
    input = get_person_input(project_fixture)
    saved = person_service.save_person(input)
    empty = person_service.filter_people(dtos.FilterPeopleDTO(sex=vo.Sex.FEMALE))

    assert empty.total == 0

    non_empty = person_service.filter_people(
        dtos.FilterPeopleDTO(sex=saved.basic_details.sex)
    )

    assert non_empty.total == 1


def test_filter_people_by_genre(
    project_fixture: ProjectFixture, person_service: PersonService
):
    input = get_person_input(project_fixture)
    saved = person_service.save_person(input)
    empty = person_service.filter_people(
        dtos.FilterPeopleDTO(genre=vo.Genre.INTERSEXUAL)
    )

    assert empty.total == 0

    non_empty = person_service.filter_people(
        dtos.FilterPeopleDTO(genre=saved.basic_details.genre)
    )

    assert non_empty.total == 1


def test_filter_people_by_responsibles(
    project_fixture: ProjectFixture, person_service: PersonService
):
    input = get_person_input(project_fixture)
    saved = person_service.save_person(input)
    empty = person_service.filter_people(
        dtos.FilterPeopleDTO(responsibles=["nonvalidresponsibleid"])
    )

    assert empty.total == 0

    non_empty = person_service.filter_people(
        dtos.FilterPeopleDTO(responsibles=[saved.basic_details.responsible.id])
    )

    assert non_empty.total == 1


def test_filter_people_by_projects(
    project_fixture: ProjectFixture, person_service: PersonService
):
    input = get_person_input(project_fixture)
    saved = person_service.save_person(input)
    empty = person_service.filter_people(
        dtos.FilterPeopleDTO(projects=["nonvalidprojectid"])
    )

    assert empty.total == 0

    non_empty = person_service.filter_people(
        dtos.FilterPeopleDTO(projects=[id.id for id in saved.projects])
    )

    assert non_empty.total == 1


def get_update_basic_details_input(
    person_id: str, updated_by: str
) -> UpdateBasicDetailsInput:
    return UpdateBasicDetailsInput(
        person_id=person_id,
        name="OtherName",
        surname="OtherSurname",
        alias="Alias",
        birthdate=datetime.now(),
        sex=vo.Sex.MALE.value,
        genre=vo.Genre.HETERO.value,
        responsible=updated_by,
        updated_by=updated_by,
    )


def test_update_basic_details_successfully(
    project_fixture: ProjectFixture, person_service: PersonService, admin_user_id: str
):
    saved = person_service.save_person(get_person_input(project_fixture))

    assert saved._version == 2

    updated = person_service.update_basic_details(
        get_update_basic_details_input(saved.id.id, admin_user_id)
    )

    assert updated._version == 3


def get_change_photo_input(person_id: str, changed_by: str) -> ChangePersonPhotoInput:
    source_file = Path(__file__).parent / "files/500px-Albert_Einstein_Head_cleaned.jpg"
    with open(source_file, "rb") as photo:
        return ChangePersonPhotoInput(
            person_id=person_id,
            filetype="image/jpg",
            filename="albert.jpg",
            content=photo.read(),
            changed_by=changed_by,
        )


def test_change_person_photo_successfully(
    project_fixture: ProjectFixture, person_service: PersonService, admin_user_id: str
):
    saved = person_service.save_person(get_person_input(project_fixture))
    updated = person_service.change_person_photo(
        get_change_photo_input(saved.id.id, admin_user_id)
    )

    reloaded = person_service.load_person(updated.id)

    assert reloaded._version == 3
    assert reloaded.photo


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
            updated_by=vo.UserId(admin_user_id),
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
