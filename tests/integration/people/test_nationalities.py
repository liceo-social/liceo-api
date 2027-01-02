from datetime import datetime


from liceo.people.application.service import (
    CreatePersonInput,
    PersonService,
)
from liceo.people.domain import errors, vo, commands
from liceo.people.application import service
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


def test_add_nationality_successfully(
    project_fixture: ProjectFixture, person_service: PersonService, admin_user_id: str
):
    saved = person_service.save_person(get_person_input(project_fixture))
    nationality_id = person_service.add_nationality(
        service.AddNationalityInput(
            person_id=saved.id,
            added_by=vo.UserId(admin_user_id),
            country_code="es",
            country_name="spain",
            type="BIRTH",
            notes="notes",
            use_birth_date=True,
            start_at=None,
            ends_at=None,
        )
    )

    assert nationality_id
    nationalities = person_service.get_person_nationalities(saved.id)

    assert len(nationalities) == 1
    assert nationalities.first.country_code == "es"
    assert nationalities.first.country_name == "spain"
    assert nationalities.first.person_id == saved.id
    assert nationalities.first.start_at == saved.basic_details.birthdate.date()
    assert nationalities.first.type == "BIRTH"
    assert nationalities.first.notes == "notes"


def test_update_nationality_successfully(
    project_fixture: ProjectFixture, person_service: PersonService, admin_user_id: str
):
    person = person_service.save_person(get_person_input(project_fixture))
    nationality_id = person_service.add_nationality(
        service.AddNationalityInput(
            person_id=person.id,
            added_by=vo.UserId(admin_user_id),
            country_code="es",
            country_name="spain",
            type="BIRTH",
            notes=None,
            use_birth_date=True,
            start_at=None,
            ends_at=None,
        )
    )

    reloaded = person_service.load_person(person.id)
    nationality_to_update = reloaded.nationalities.first

    assert nationality_to_update.id == nationality_id

    person_service.update_nationality(
        service.UpdateNationalityInput(
            person_id=reloaded.id,
            nationality_id=nationality_to_update.id,
            updated_by=vo.UserId(admin_user_id),
            country_code="us",
            country_name="united states",
            type="PARENTHOOD",
            notes=None,
            use_birth_date=False,
            start_at=datetime.now(),
            ends_at=datetime.now(),
        )
    )

    nationality_updated = person_service.get_nationality(
        service.GetNationalityInput(
            person_id=reloaded.id, nationality_id=nationality_to_update.id
        )
    )

    assert nationality_updated.country_code == "us"
    assert nationality_updated.country_name == "united states"
    assert nationality_updated.type == "PARENTHOOD"
    assert nationality_updated.start_at
    assert nationality_updated.ends_at


def test_delete_nationality_successfully(
    project_fixture: ProjectFixture, person_service: PersonService, admin_user_id: str
):
    person = person_service.save_person(get_person_input(project_fixture))
    nationality_id = person_service.add_nationality(
        service.AddNationalityInput(
            person_id=person.id,
            added_by=vo.UserId(admin_user_id),
            country_code="es",
            country_name="spain",
            type="BIRTH",
            notes=None,
            use_birth_date=True,
            start_at=None,
            ends_at=None,
        )
    )

    reloaded = person_service.load_person(person.id)
    assert len(reloaded.nationalities) == 1

    person_service.delete_nationality(
        service.DeleteNationalityInput(
            person_id=reloaded.id,
            deleted_by=vo.UserId(admin_user_id),
            nationality_id=nationality_id,
        )
    )

    reloaded = person_service.load_person(reloaded.id)
    assert len(reloaded.nationalities) == 0
