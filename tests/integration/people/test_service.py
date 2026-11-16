from datetime import datetime

from liceo.infra.domain.vo import Pagination
from liceo.people.application import dtos
from liceo.people.application.service import PersonService
from liceo.people.domain import vo

from .fixtures import ProjectFixture


def test_service_dependency_exists(
    project_fixture: ProjectFixture, person_service: PersonService
):
    saved_person = person_service.save_person(
        dtos.CreatePersonDTO(
            name="Bruce",
            surname="Dickinson",
            alias="Bruce",
            birthdate=datetime.now(),
            sex=vo.Sex.MALE,
            genre=vo.Genre.HETERO,
            emergency_contact_type="EMAIL",
            emergency_contact_value="bruce@liceo.social",
            emergency_contact_relationship="FAMILY",
            emergency_contact_notes="note",
            official_id_type="DNI",
            official_id_expiration_date=datetime.now(),
            official_id_value="national-id",
            created_by=project_fixture.created_by,
            responsible=project_fixture.created_by,
            projects=[project_fixture.id],
        )
    )

    assert saved_person
    assert saved_person.id.id
    assert saved_person.responsible.id
    assert saved_person.created_by.id
    assert len(saved_person.projects) == 1

    paged_people = person_service.filter_people(
        dtos.FilterPeopleDTO(name="Bruce", pagination=Pagination())
    )

    assert paged_people.total == 1
