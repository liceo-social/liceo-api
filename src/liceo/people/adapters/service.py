from dataclasses import dataclass

from liceo.contracts.projects import (
    AddMemberToProjectsInput,
    AddMemberToProjectsPort,
    IsCoordinatorInProjectsInput,
    IsCoordinatorInProjectsPort,
)
from liceo.infra.domain.vo import Paged
from liceo.labs.db.core import AbstractService, managed_service, transactional
from liceo.labs.sherlock.application.service import EventStoreService
from liceo.storage.application.storage import Storage

from ..adapters import mappers
from ..application import service
from ..application.dtos import (
    AddPersonFileDTO,
    FilterPeopleDTO,
    PersonDTO,
)
from ..application.repository import PersonRepository
from ..domain.entities import Person
from ..domain.errors import PersonNotFound
from ..domain.vo import Enrollment, File, PersonId, UserId


@dataclass
@managed_service
class DatabasePersonService(service.PersonService, AbstractService):
    repository: PersonRepository
    storage: Storage
    add_member_to_projects_port: AddMemberToProjectsPort
    is_coordinator_in_projects_port: IsCoordinatorInProjectsPort
    event_store: EventStoreService

    def load_person(self, id: PersonId) -> Person | None:
        return self.repository.load(id)

    def get_create_command(
        self, input: service.CreatePersonInput
    ) -> Person.CreatePersonCommand:
        is_responsible_from_projects = (
            self.is_coordinator_in_projects_port.is_coordinator_in_projects(
                IsCoordinatorInProjectsInput(
                    coordinator_id=input.responsible, project_ids=input.projects
                )
            )
        )
        return mappers.Create.from_input_to_create_person_command(
            id=self.repository.generate_person_id(),
            input=input,
            is_responsible_from_projects=is_responsible_from_projects,
        )

    @transactional()
    def save_person(self, input: service.CreatePersonInput) -> Person | None:
        # save basic details to db
        saved = self.repository.save_person(
            Person.create(self.get_create_command(input))
        )
        # save emergency contact
        self.repository.save_person_contact(
            mappers.Create.create_person_contact_input(saved.id.id, input)
        )
        # save person emergency contact
        self.repository.save_person_identification(
            mappers.Create.create_person_identification_dto(saved)
        )
        # add person to projects
        self.add_member_to_projects_port.add_member_to_projects(
            AddMemberToProjectsInput(
                person_id=saved.id.id,
                project_ids=input.projects,
                added_by=input.created_by,
            )
        )
        # create enrollment
        self.repository.save_person_enrollment(
            person=saved,
            enrollment=Enrollment(
                enrolled_by=UserId(input.created_by),
                enrolled_at=input.enrolled_at,
                disenrolled_at=None,
                disenrolled_by=None,
                disenrolled_approved_by=None,
                disenrolled_code=None,
                disenrolled_notes=None,
            ),
        )

        # track events
        self.event_store.append(saved)
        return saved

    def filter_people(self, input: service.FilterPeopleInput) -> Paged[PersonDTO]:
        return self.repository.filter_people(
            FilterPeopleDTO(
                name=input.name,
                surname=input.surname,
                alias=input.alias,
                projects=input.projects,
                responsibles=input.responsibles,
                pagination=input.pagination,
                sex=input.sex,
                genre=input.genre,
                age_from=input.age_from,
                age_to=input.age_to,
                include_inactive=input.include_inactive,
            )
        )

    def get_person_file_dto(
        self, person: Person, photo: service.ChangePersonPhotoInput
    ) -> AddPersonFileDTO:
        path = f"person/{person.id.id}/images/{photo.filename}"
        self.storage.write(path, photo.content)
        return mappers.Create.from_person_to_image_dto(
            photo=photo, path=path, person=person
        )

    @transactional()
    def change_person_photo(self, input: service.ChangePersonPhotoInput) -> Person:
        # loading person we want to change the photo
        person = self.repository.load(PersonId(id=input.person_id))
        # nothing to do if there is no person
        if not person:
            raise PersonNotFound()
        # save foreign table (storage)
        photo_file = self.repository.add_person_file(
            self.get_person_file_dto(person, input)
        )
        # update domain entity (person aggregate)
        person = person.change_photo(
            mappers.Edit.photo_file_to_change_photo_cmd(photo_file)
        )
        # update domain table (person)
        self.repository.update_person_photo(
            version=person._version, person_id=person.id.id, photo_id=photo_file.id
        )
        # return entity domain updated
        self.event_store.append(person)
        return person

    @transactional()
    def update_basic_details(
        self, input: service.UpdateBasicDetailsInput
    ) -> Person | None:
        person = self.repository.load(PersonId(id=input.person_id))

        if not person:
            return

        person.update_basic_details(mappers.Edit.from_update_input_to_cmd(input))
        self.repository.update_person_basic_details(person)
        self.event_store.append(person)
        return person

    def download_photo(self, input: service.PhotoDownloadInput) -> File | None:
        photo = self.repository.find_person_photo(input.person_id)

        if not photo:
            return

        return File(data=self.storage.read(photo.path), content_type=photo.filetype)
