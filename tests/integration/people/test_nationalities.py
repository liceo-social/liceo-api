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


def test_get_person_contacts(
    project_fixture: ProjectFixture, person_service: PersonService, admin_user_id: str
):
    saved = person_service.save_person(get_person_input(project_fixture))
    saved = person_service.add_nationality(
        service.AddNationalityInput(
            person_id=saved.id,
            added_by=vo.UserId(admin_user_id),
            country_code="es",
            country_name="spain",
            type="BIRTH",
            use_birth_date=True,
            ends_at=None,
        )
    )

    reloaded = person_service.load_person(saved.id)

    assert len(saved.nationalities) == 1
    assert reloaded.nationalities.first.created_by.id == admin_user_id
    assert reloaded.nationalities.first.country_code == "es"
    assert reloaded.nationalities.first.country_name == "spain"
    assert reloaded.nationalities.first.person_id == saved.id
    assert reloaded.nationalities.first.start_at == saved.basic_details.birthdate
    assert reloaded.nationalities.first.type == "BIRTH"
