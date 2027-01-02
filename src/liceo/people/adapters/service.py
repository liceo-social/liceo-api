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
from ..domain import commands, entities, vo, errors


@dataclass
@managed_service
class DatabasePersonService(service.PersonService, AbstractService):
    repository: PersonRepository
    storage: Storage
    add_member_to_projects_port: AddMemberToProjectsPort
    is_coordinator_in_projects_port: IsCoordinatorInProjectsPort
    event_store: EventStoreService

    def load_person(self, id: vo.PersonId) -> entities.Person | None:
        return self.repository.load(id)

    def get_create_command(
        self, input: service.CreatePersonInput
    ) -> commands.CreatePersonCommand:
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
    def save_person(self, input: service.CreatePersonInput) -> entities.Person | None:
        # save basic details to db
        saved = self.repository.save_person(
            entities.Person.create(self.get_create_command(input))
        )
        # save emergency contact
        self.repository.save_person_contact(saved.emergency_contact)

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
            enrollment=vo.Enrollment(
                enrolled_by=vo.UserId(input.created_by),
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
        self, person: entities.Person, photo: service.ChangePersonPhotoInput
    ) -> AddPersonFileDTO:
        path = f"person/{person.id.id}/images/{photo.filename}"
        self.storage.write(path, photo.content)
        return mappers.Create.from_person_to_image_dto(
            photo=photo, path=path, person=person
        )

    @transactional()
    def change_person_photo(
        self, input: service.ChangePersonPhotoInput
    ) -> entities.Person:
        # loading person we want to change the photo
        person = self.repository.load(vo.PersonId(id=input.person_id))
        # nothing to do if there is no person
        if not person:
            raise errors.PersonNotFound()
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
    ) -> entities.Person | None:
        person = self.repository.load(vo.PersonId(id=input.person_id))

        if not person:
            return

        person.update_basic_details(mappers.Edit.from_update_input_to_cmd(input))
        self.repository.update_person_basic_details(person)
        self.event_store.append(person)
        return person

    def download_photo(self, input: service.PhotoDownloadInput) -> vo.File | None:
        photo = self.repository.find_person_photo(input.person_id)

        if not photo:
            return

        return vo.File(data=self.storage.read(photo.path), content_type=photo.filetype)

    def get_person_contacts(self, id: vo.PersonId) -> list[vo.Contact]:
        return self.repository.find_all_contacts_by_person(id)

    def get_person_contact(self, input: service.GetContactInput) -> vo.Contact:
        contact = self.repository.find_contact_by_person_and_id(
            input.person_id.id, input.contact_id.id
        )

        if not contact:
            raise errors.ContactNotFound()

        return contact

    @transactional()
    def delete_person_contact(self, input: service.DeleteContactInput) -> vo.Contact:
        person = self.load_person(input.person_id)

        # check person exists
        if not person:
            raise errors.PersonNotFound()

        # deleting contact from person
        person = person.delete_contact(
            commands.DeleteContactCommand(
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
    def add_person_contact(self, input: service.AddContactInput) -> vo.ContactId:
        person = self.repository.load(vo.PersonId(input.person_id))

        if not person:
            raise errors.PersonNotFound()

        # generate new contact id
        contact_id = self.repository.generate_contact_id()

        person = person.add_contact(
            commands.AddContactCommand(
                added_by=vo.UserId(input.added_by),
                id=contact_id,
                name=input.name,
                type=vo.ContactType(input.type),
                value=input.value,
                relationship=vo.ContactRelationship(input.relationship),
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
    def update_person_contact(self, input: service.UpdateContactInput) -> vo.ContactId:
        person = self.repository.load(vo.PersonId(input.person_id))

        if not person:
            raise errors.PersonNotFound()

        person.update_contact(
            commands.UpdateContactCommand(
                contact_id=vo.ContactId(input.contact_id),
                name=input.name,
                value=input.value,
                type=vo.ContactType(input.type),
                relationship=vo.ContactRelationship(input.relationship),
                is_emergency=input.is_emergency,
                notes=input.notes,
                updated_by=vo.UserId(input.updated_by),
            )
        )

        # getting contact to be able to persist to database
        contact_to_update = person.contacts.get(vo.ContactId(input.contact_id))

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
    ) -> vo.ContactId:
        person = self.repository.load(input.person_id)

        if not person:
            raise errors.PersonNotFound()

        # getting ref of previous to persist update later on
        previous = person.emergency_contact

        # if previous and expected are equals nothing to do
        if previous.id == input.contact_id:
            return input.contact_id

        # ensure business restrictions
        person.change_emergency_contact(
            commands.ChangeEmergencyContactCommand(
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

    def get_person_nationalities(self, person_id: vo.PersonId) -> list[vo.Nationality]:
        return self.repository.find_all_nationalities_by_person(person_id)

    @transactional()
    def add_nationality(self, input: service.AddNationalityInput) -> vo.NationalityId:
        person = self.repository.load(input.person_id)

        if not person:
            raise errors.PersonNotFound()

        # nationality_id
        nationality_id = self.repository.generate_nationality_id()

        # domain addition
        person.add_nationality(
            commands.AddNationalityCommand(
                id=nationality_id,
                added_by=input.added_by,
                country_code=input.country_code,
                country_name=input.country_name,
                type=input.type,
                notes=input.notes,
                use_birth_date=input.use_birth_date,
                start_at=input.start_at,
                ends_at=input.ends_at,
            )
        )

        # persist new nationality
        self.repository.save_nationality(
            person.nationalities.get(nationality_id), input.added_by
        )

        # update person metadata
        self.repository.update_person_metadata(person)

        # events
        return nationality_id

    def get_nationality(self, input: service.GetNationalityInput) -> vo.Nationality:
        return self.repository.find_nationality_by_person_and_id(
            input.person_id, input.nationality_id
        )

    @transactional()
    def update_nationality(
        self, input: service.UpdateNationalityInput
    ) -> vo.NationalityId:
        person = self.repository.load(input.person_id)

        if not person:
            raise errors.PersonNotFound()

        # domain addition
        person.update_nationality(
            commands.UpdateNationalityCommand(
                id=input.nationality_id,
                updated_by=input.updated_by,
                country_code=input.country_code,
                country_name=input.country_name,
                type=input.type,
                notes=input.notes,
                use_birth_date=input.use_birth_date,
                start_at=input.start_at,
                ends_at=input.ends_at,
            )
        )

        # persist new nationality
        self.repository.save_nationality(
            person.nationalities.get(input.nationality_id), input.updated_by
        )

        # update person metadata
        self.repository.update_person_metadata(person)

        # events
        return input.nationality_id

    @transactional()
    def delete_nationality(
        self, input: service.DeleteNationalityInput
    ) -> vo.NationalityId:
        person = self.load_person(input.person_id)

        # check person exists
        if not person:
            raise errors.PersonNotFound()

        nationality = person.nationalities.get(input.nationality_id)

        if not nationality:
            raise errors.NationalityNotFound()

        person = person.delete_nationality(
            commands.DeleteNationalityCommand(
                deleted_by=input.deleted_by,
                nationality_id=input.nationality_id,
            )
        )

        self.repository.delete_person_nationality(nationality)

        # updating person metadata
        self.repository.update_person_metadata(person)

        # updating events
        self.event_store.append(person)

        # return deleted id
        return input.nationality_id
