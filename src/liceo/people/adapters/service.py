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
from ..application.dtos import AddPersonFileDTO, FilterPeopleDTO, PersonDTO
from ..application.repository import PersonRepository
from ..domain.entities import Person
from ..domain.errors import ContactNotFound, PersonNotFound
from ..domain.vo import (
    Contact,
    ContactId,
    ContactRelationship,
    ContactType,
    Enrollment,
    File,
    PersonId,
    UserId,
    NationalityId,
    Nationality,
)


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
            contact_id=self.repository.generate_contact_id(),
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
        self.repository.save_person_contact(saved.contacts[-1])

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

    def get_person_contacts(self, id: PersonId) -> list[Contact]:
        return self.repository.find_all_contacts_by_person(id)

    def get_person_contact(self, input: service.GetContactInput) -> Contact:
        contact = self.repository.find_contact_by_person_and_id(
            input.person_id.id, input.contact_id.id
        )

        if not contact:
            raise ContactNotFound()

        return contact

    @transactional()
    def delete_person_contact(self, input: service.DeleteContactInput) -> Contact:
        person = self.load_person(input.person_id)

        # check person exists
        if not person:
            raise PersonNotFound()

        # deleting contact from person
        person = person.delete_contact(
            Person.DeleteContactCommand(
                contact_id=input.contact_id, deleted_by=input.deleted_by
            )
        )

        # deleting contact from database
        self.repository.delete_person_contact(
            person_id=input.person_id, contact_id=input.contact_id
        )

        # updating person metadata
        self.repository.update_person_metadata(person)

        # updating events
        self.event_store.append(person)

        # return deleted id
        return input.contact_id

    @transactional()
    def add_person_contact(self, input: service.AddContactInput) -> ContactId:
        person = self.repository.load(PersonId(input.person_id))

        if not person:
            raise PersonNotFound()

        # generate new contact id
        contact_id = self.repository.generate_contact_id()

        person = person.add_contact(
            Person.AddContactCommand(
                added_by=UserId(input.added_by),
                id=contact_id,
                name=input.name,
                type=ContactType(input.type),
                value=input.value,
                relationship=ContactRelationship(input.relationship),
                notes=input.notes,
                is_emergency=input.is_emergency,
            )
        )

        # persist person's contacts changes
        for contact in person.contacts:
            self.repository.save_person_contact(contact)

        # update person metadata
        self.repository.update_person_metadata(person)

        # add events
        self.event_store.append(person)

        # return added contact id
        return contact_id

    @transactional()
    def update_person_contact(self, input: service.UpdateContactInput) -> ContactId:
        person = self.repository.load(PersonId(input.person_id))

        if not person:
            raise PersonNotFound()

        person.update_contact(
            Person.UpdateContactCommand(
                contact_id=ContactId(input.contact_id),
                name=input.name,
                value=input.value,
                type=ContactType(input.type),
                relationship=ContactRelationship(input.relationship),
                is_emergency=input.is_emergency,
                notes=input.notes,
                updated_by=UserId(input.updated_by),
            )
        )

        # getting contact to be able to persist to database
        contact_to_update = person._find_contact_by_id(ContactId(input.contact_id))

        # persist person's contacts changes
        for contact in person.contacts:
            self.repository.save_person_contact(contact)

        # update person metadata
        self.repository.update_person_metadata(person)

        # add events
        self.event_store.append(person)

        # return added contact id
        return contact_to_update.id

    @transactional()
    def change_person_emergency_contact(
        self, input: service.ChangeEmergencyContactInput
    ) -> ContactId:
        person = self.repository.load(input.person_id)

        if not person:
            raise PersonNotFound()

        # getting ref of previous to persist update later on
        previous = person.emergency_contact

        # if previous and expected are equals nothing to do
        if previous.id == input.contact_id:
            return input.contact_id

        # ensure business restrictions
        person.change_emergency_contact(
            Person.ChangeEmergencyContactCommand(
                changed_by=input.changed_by, new_emergency_contact=input.contact_id
            )
        )

        # update person metadata
        self.repository.update_person_metadata(person)

        # add events
        self.event_store.append(person)

        # update previous
        self.repository.save_person_contact(previous)

        # update new emergency contact
        self.repository.save_person_contact(person.emergency_contact)

        # if everything went ok we return the new emergency contact id
        return input.contact_id

    def list_nationalities(self, person_id: PersonId) -> list[Nationality]:
        return []

    @transactional()
    def add_nationality(self, input: service.AddNationalityInput) -> NationalityId:
        pass

    def get_nationality(self, input: service.GetNationalityInput) -> Nationality:
        pass

    @transactional()
    def update_nationality(
        self, input: service.UpdateNationalityInput
    ) -> NationalityId:
        pass

    @transactional()
    def delete_nationality(
        self, input: service.DeleteNationalityInput
    ) -> NationalityId:
        pass
