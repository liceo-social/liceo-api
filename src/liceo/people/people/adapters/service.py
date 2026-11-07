from dataclasses import dataclass
from liceo.labs.db.core import AbstractService, managed_service, transactional
from liceo.labs.sherlock.application.service import EventStoreService
from liceo.people.contacts.application.service import PersonContactService
from liceo.people.identifications.application.service import PersonIdentificationService
from liceo.people.projects.application.service import ProjectService
from liceo.people.projects.application.dtos import (
    IsCoordinatorInProjectsDTO,
    AddMemberToProjectsDTO,
)
from liceo.infra.domain.vo import Paged
from ..application import service, dtos, repository
from ..domain import entities
from . import mappers


@dataclass
@managed_service
class DatabasePersonService(service.PersonService, AbstractService):
    people: repository.PersonRepository
    contacts: PersonContactService
    projects: ProjectService
    images: repository.PeopleImagesRepository
    identifications: PersonIdentificationService
    event_store: EventStoreService


    def _save_person_photo(self, person: entities.Person) -> None:
        if person.basic_details.photo:
            self.images.save_person_image(
                dtos.UpsertPeopleImageDTO(
                    person_id=person.id.id,
                    photo_id=person.basic_details.photo,
                    dimension="original",
                    created_by=person.created_by.id,
                    created_at=person.created_at
                )
            )

    @transactional()
    def save_person(self, dto: dtos.CreatePersonDTO) -> entities.Person | None:
        person = entities.Person.create(
            mappers.Create.from_dto_to_create_person_command(
                id=self.people.generate_id(),
                dto=dto,
                is_responsible_from_projects=self.projects.is_coordinator_in_projects(
                    IsCoordinatorInProjectsDTO(dto.responsible, dto.projects)
                ),
            )
        )
        # saving person details
        saved = self.people.save_person(person)
        self._save_person_photo(saved)
        self.event_store.append(person)
        # saving emergency contact
        self.contacts.save_contact(
            mappers.Create.from_person_to_create_emergency_dto(person)
        )
        # saving main id
        main_id = mappers.Create.from_person_to_create_identification_dto(person)
        if main_id:
            self.identifications.save_identification(main_id)
        # saving person in projects assigned
        self.projects.add_new_member_to_projects(
            AddMemberToProjectsDTO(
                person_id=saved.id.id,
                created_by=saved.created_by.id,
                project_ids=dto.projects,
            )
        )
        # return registered person
        return saved

    def filter_people(self, dto: dtos.FilterPeopleDTO) -> Paged[dtos.PersonDTO]:
        return self.people.filter_people(dto)