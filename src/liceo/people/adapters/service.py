from dataclasses import dataclass

from liceo.infra.domain.vo import Paged
from liceo.labs.db.core import AbstractService, managed_service, transactional
from liceo.labs.sherlock.application.service import EventStoreService
from liceo.projects.application.dtos import IsCoordinatorInProjectsDTO
from liceo.projects.application.service import ProjectService
from liceo.storage.application.storage import Storage

from ..adapters import mappers
from ..application.dtos import (
    AddPersonFileDTO,
    ChangePersonPhotoDTO,
    CreatePersonDTO,
    FilterPeopleDTO,
    PersonDTO,
    PhotoDownloadDTO,
    UpdateBasicDetailsDTO,
)
from ..application.repository import PersonRepository
from ..application.service import PersonService
from ..domain.entities import Person
from ..domain.errors import PersonNotFound
from ..domain.vo import File, PersonId


@dataclass
@managed_service
class DatabasePersonService(PersonService, AbstractService):
    repository: PersonRepository
    projects: ProjectService
    storage: Storage
    event_store: EventStoreService

    def get_create_command(self, dto: CreatePersonDTO) -> Person.CreatePersonCommand:
        return mappers.Create.from_dto_to_create_person_command(
            id=self.repository.generate_person_id(),
            dto=dto,
            is_responsible_from_projects=self.projects.is_coordinator_in_projects(
                IsCoordinatorInProjectsDTO(dto.responsible, dto.projects)
            ),
        )

    @transactional()
    def save_person(self, dto: CreatePersonDTO) -> Person | None:
        # save basic details to db
        saved = self.repository.save_person(Person.create(self.get_create_command(dto)))
        # save emergency contact
        self.repository.save_person_contact(
            mappers.Create.create_person_contact_dto(saved.id.id, dto)
        )
        # save person emergency contact
        self.repository.save_person_identification(
            mappers.Create.create_person_identification_dto(saved)
        )
        # add person to projects
        self.projects.add_new_member_to_projects(
            mappers.Create.add_member_to_projects_dto(saved, dto.projects)
        )
        # track events
        self.event_store.append(saved)
        return saved

    def filter_people(self, dto: FilterPeopleDTO) -> Paged[PersonDTO]:
        return self.repository.filter_people(dto)

    def get_person_file_dto(
        self, person: Person, photo: ChangePersonPhotoDTO
    ) -> AddPersonFileDTO:
        path = f"person/{person.id.id}/images/{photo.filename}"
        self.storage.write(path, photo.content)
        return mappers.Create.from_person_to_image_dto(
            photo=photo, path=path, person=person
        )

    @transactional()
    def change_person_photo(self, dto: ChangePersonPhotoDTO) -> Person:
        # loading person we want to change the photo
        person = self.repository.load(PersonId(id=dto.person_id))
        # nothing to do if there is no person
        if not person:
            raise PersonNotFound()
        # save foreign table (storage)
        photo_file = self.repository.add_person_file(
            self.get_person_file_dto(person, dto)
        )
        # update domain table (person)
        self.repository.update_person_photo(
            person_id=person.id.id, photo_id=photo_file.id
        )
        # update domain entity (person aggregate)
        person = person.change_photo(
            mappers.Edit.photo_file_to_change_photo_cmd(photo_file)
        )
        # return entity domain updated
        self.event_store.append(person)
        return person

    @transactional()
    def update_basic_details(self, dto: UpdateBasicDetailsDTO) -> Person | None:
        person = self.repository.load(PersonId(id=dto.person_id))

        if not person:
            return

        person.update_basic_details(mappers.Edit.from_update_dto_to_cmd(dto))
        self.repository.update_person_basic_details(person)
        self.event_store.append(person)
        return person

    def download_photo(self, dto: PhotoDownloadDTO) -> File | None:
        photo = self.repository.find_person_photo(dto.person_id)

        if not photo:
            return

        return File(data=self.storage.read(photo.path), content_type=photo.filetype)
