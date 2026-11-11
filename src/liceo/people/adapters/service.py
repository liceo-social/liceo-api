from dataclasses import dataclass
from liceo.labs.db.core import AbstractService, managed_service, transactional
from liceo.labs.sherlock.application.service import EventStoreService
from liceo.projects.application.service import ProjectService
from liceo.projects.application.dtos import IsCoordinatorInProjectsDTO
from liceo.infra.domain.vo import Paged
from liceo.storage.application.storage import Storage
from ..application.service import PersonService
from ..application.repository import PersonRepository
from ..application.dtos import PersonDTO, CreatePersonDTO, FilterPeopleDTO, PhotoDTO, ChangePersonPhotoDTO
from ..domain.entities import Person
from ..domain.vo import PersonFile, PersonId
from ..adapters import mappers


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

    def _save_image(self, person: Person, photo: ChangePersonPhotoDTO) -> PersonFile:
        path = f"person/{person.id.id}/images/{photo.filename}"
        self.storage.write(path, photo.content)
        return self.repository.add_person_file(
            mappers.Create.from_person_to_image_dto(
                photo=photo, 
                path=path, 
                person=person
            )
        )

    @transactional()
    def save_person(self, dto: CreatePersonDTO) -> Person | None:        
        saved = self.repository.save_person(Person.create(self.get_create_command(dto)))
        # TODO missing contact
        self.repository.save_person_identification(mappers.Create.from_person_to_create_identification_dto(saved))
        self.projects.add_new_member_to_projects(mappers.Create.from_person_to_add_to_projects_dto(saved, dto.projects))
        self.event_store.append(saved)
        return saved

    def filter_people(self, dto: FilterPeopleDTO) -> Paged[PersonDTO]:
        return self.repository.filter_people(dto)

    @transactional()
    def change_person_photo(self, dto: ChangePersonPhotoDTO) -> Person:
        person = self.repository.load(PersonId(dto.person_id))
        # if (not person):
        #     raise Exception("")        
        # save foreign table (storage)
        photo_file = self._save_image(person, dto)
        # update domain table (person)
        self.repository.update_person_photo(person_id=person.id.id, photo_id=photo_file.id)
        # update domain entity (person aggregate)
        person = person.add_photo(mappers.Edit.photo_file_to_change_photo_cmd(photo_file))
        # return entity domain updated
        self.event_store.append(person)
        return person