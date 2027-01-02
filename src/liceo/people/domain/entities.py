from datetime import datetime
from typing import Dict, Callable, override
from liceo.labs.sherlock.domain.collections import TrackedCollection
from liceo.labs.sherlock.domain.entities import AggregateEvent
from liceo.infra.domain.entities import AuditableAggregate
from liceo.infra.domain.error import ValidationError

from ..domain import checks, commands, errors, mappers, vo, constants, events


class Person(AuditableAggregate[vo.PersonId, vo.UserId]):
    enrollment: vo.Enrollment
    basic_details: vo.BasicDetails
    photo: vo.PhotoId
    main_id: vo.Identification | None
    projects: list[vo.ProjectId]
    contacts: TrackedCollection[vo.Contact, vo.ContactId]
    nationalities: TrackedCollection[vo.Nationality, vo.NationalityId]

    def __init__(self, id: vo.PersonId, version: int = 0):
        super().__init__(id)
        self._version = version
        self.projects = []
        self.contacts = TrackedCollection()
        self.nationalities = TrackedCollection()
        self.main_id = None

    @staticmethod
    def create(cmd: commands.CreatePersonCommand):
        checks.check_basic_details(cmd)

        if not cmd.has_projects():
            raise ValidationError(field="projects")

        if not cmd.is_responsible_from_projects:
            raise ValidationError(field="responsible.not_coordinator")

        if not cmd.emergency_contact:
            raise ValidationError(field="emergency_contact")

        if not cmd.enrolled_at:
            raise ValidationError(field="enrolled_at")

        person = Person(cmd.id).append(mappers.to_person_created_event(cmd))

        return person.append(mappers.to_person_enrolled_event(cmd))

    def _apply_person_created(self, event: events.PersonCreated):
        self.mark_created_by(event.created_by)
        self.basic_details = vo.BasicDetailsFields(
            name=event.name,
            surname=event.surname,
            alias=event.alias,
            birthdate=event.birthdate,
            sex=event.sex,
            genre=event.genre,
            responsible=vo.Responsible(id=event.responsible),
        )
        event.emergency_contact.person_id = self.id
        self.contacts.append(event.emergency_contact)
        self.main_id = event.main_id

        for project_id in self.projects:
            self.projects.append(project_id)

    def _apply_person_enrolled(self, event: events.PersonEnrolled):
        self.enrollment = vo.Enrollment(
            enrolled_at=event.enrolled_at,
            enrolled_by=event.enrolled_by,
            disenrolled_at=None,
            disenrolled_by=None,
            disenrolled_approved_by=None,
            disenrolled_code=None,
            disenrolled_notes=None,
        )

    def change_photo(self, cmd: commands.ChangePhotoCommand):
        return self.append(mappers.to_photo_changed_event(cmd))

    def _apply_photo_changed(self, event: events.PhotoChanged):
        self.mark_updated_by(event.changed_by)
        self.photo = event.photo

    def update_basic_details(self, cmd: commands.UpdateBasicDetailsCommand):
        checks.check_basic_details(cmd)

        if not cmd.responsible:
            raise ValidationError(field="responsible")

        return self.append(mappers.to_basic_details_updated_event(cmd))

    def _apply_basic_details_updated(self, event: events.BasicDetailsUpdated):
        self.mark_updated_by(event.updated_by)
        self.basic_details = vo.BasicDetailsFields(
            name=event.name,
            surname=event.surname,
            alias=event.alias,
            birthdate=event.birthdate,
            sex=event.sex,
            genre=event.genre,
            responsible=vo.Responsible(id=event.responsible),
        )

    def add_contact(self, cmd: commands.AddContactCommand):
        if cmd.relationship != vo.ContactRelationship.OWN and not cmd.name:
            raise ValidationError("name")

        self.append(mappers.to_contact_added_event(cmd))

        if cmd.is_emergency:
            previous_id = self.emergency_contact.id
            for contact in self.contacts:
                contact.is_emergency = False

            return self.append(
                mappers.to_emergency_contact_changed_when_adding_contact(
                    previous_id, cmd
                )
            )

        return self

    def _apply_contact_added(self, event: events.ContactAdded):
        self.contacts.append(
            vo.Contact(
                id=event.id,
                person_id=self.id,
                name=event.name,
                type=event.type,
                is_emergency=event.is_emergency,
                relationship=event.relatioship,
                value=event.value,
                notes=event.notes,
                created_by=event.added_by,
                created_at=datetime.now(),
            )
        )

    def delete_contact(self, cmd: commands.DeleteContactCommand):
        contact_to_delete = self.contacts.get(cmd.contact_id)

        if not contact_to_delete:
            raise errors.ContactNotFound()

        if len(self.contacts) == 1:
            raise errors.ThereMustBeAtLeastOneContact()

        if len(self.contacts) > 1 and contact_to_delete.is_emergency:
            raise errors.CantDeleteEmergencyContact()

        return self.append(mappers.to_contact_deleted_event(cmd))

    def _apply_contact_deleted(self, event: events.ContactDeleted):
        self.mark_updated_by(event.deleted_by)
        self.contacts.remove_by_id(event.contact_id)

    def update_contact(self, cmd: commands.UpdateContactCommand):
        contact_to_update = self.contacts.get(cmd.contact_id)

        if not contact_to_update:
            raise errors.ContactNotFound()

        self.append(mappers.to_contact_updated_event(cmd))

        if cmd.is_emergency:
            previous_id = self.emergency_contact.id
            for contact in self.contacts:
                contact.is_emergency = False

            return self.append(
                mappers.to_emergency_contact_changed_when_updating_contact(
                    previous_id, cmd
                )
            )

        return self

    def _apply_contact_updated(self, event: events.ContactUpdated):
        self.mark_updated_by(event.updated_by)
        updated = self.contacts.get(event.contact_id)
        updated.name = event.name
        updated.value = event.value
        updated.type = event.type
        updated.relationship = event.relationship
        updated.notes = event.notes
        updated.is_emergency = event.is_emergency

    def change_emergency_contact(self, cmd: commands.ChangeEmergencyContactCommand):
        current_emergency_contact_id = self.emergency_contact.id
        contact_to_update = self.contacts.get(cmd.new_emergency_contact)

        if not contact_to_update:
            raise errors.ContactNotFound()

        return self.append(
            mappers.to_emergency_contact_changed(
                current_id=current_emergency_contact_id,
                next_id=contact_to_update.id,
                cmd=cmd,
            )
        )

    def _apply_emergency_contact_changed(self, event: events.EmergencyContactChanged):
        self.mark_updated_by(event.changed_by)
        if event.previous_emergency_contact:
            self.contacts.get(event.previous_emergency_contact).is_emergency = False

        self.contacts.get(event.new_emergency_contact).is_emergency = True

    def add_nationality(self, cmd: commands.AddNationalityCommand):
        if not cmd.resolve_starts_date(self.basic_details.birthdate):
            raise errors.NationalityRequiresStartDate()

        return self.append(
            mappers.to_nationality_added_event(cmd, self.basic_details.birthdate)
        )

    def _apply_nationality_added(self, event: events.NationalityAdded):
        self.mark_updated_by(event.added_by)
        self.nationalities.append(
            vo.Nationality(
                id=event.id,
                person_id=self.id,
                country_code=event.country_code,
                country_name=event.country_name,
                type=event.type,
                notes=event.notes,
                start_at=event.start_at,
                ends_at=event.ends_at,
            )
        )

    def update_nationality(self, cmd: commands.UpdateNationalityCommand):
        if not cmd.resolve_starts_date(self.basic_details.birthdate):
            raise errors.NationalityRequiresStartDate()

        return self.append(
            mappers.to_nationality_updated_event(cmd, self.basic_details.birthdate)
        )

    def _apply_nationality_updated(self, event: events.NationalityUpdated):
        self.mark_updated_by(event.updated_by)
        nationality = self.nationalities.get(event.id)
        nationality.country_code = event.country_code
        nationality.country_name = event.country_name
        nationality.type = event.type
        nationality.start_at = event.start_at
        nationality.ends_at = event.ends_at

    def delete_nationality(self, cmd: commands.DeleteNationalityCommand):
        nationality = self.nationalities.get(cmd.nationality_id)

        if not nationality:
            raise errors.NationalityNotFound()

        return self.append(
            events.NationalityDeleted(
                deleted_by=cmd.deleted_by,
                nationality_id=cmd.nationality_id,
                event_by=cmd.deleted_by,
            )
        )

    def _apply_nationality_deleted(self, event: events.NationalityDeleted):
        self.mark_updated_by(event.deleted_by)
        self.nationalities.remove_by_id(event.nationality_id)

    @override
    def get_handlers(self) -> Dict[str, Callable[[AggregateEvent], None]]:
        return {
            constants.PERSON_ENROLLED: self._apply_person_enrolled,
            constants.PERSON_CREATED: self._apply_person_created,
            constants.PERSON_PHOTO_ADDED: self._apply_photo_changed,
            constants.BASIC_DETAILS_UPDATED: self._apply_basic_details_updated,
            constants.CONTACT_ADDED: self._apply_contact_added,
            constants.CONTACT_DELETED: self._apply_contact_deleted,
            constants.CONTACT_UPDATED: self._apply_contact_updated,
            constants.CONTACT_EMERGENCY_CHANGED: self._apply_emergency_contact_changed,
            constants.NATIONALITY_UPDATED: self._apply_nationality_updated,
            constants.NATIONALITY_ADDED: self._apply_nationality_added,
            constants.NATIONALITY_DELETED: self._apply_nationality_deleted,
        }

    @property
    def active(self) -> bool:
        return self.enrollment.disenrolled_at is not None

    @property
    def emergency_contact(self) -> vo.Contact | None:
        for contact in self.contacts:
            if contact.is_emergency:
                return contact

    @property
    @override
    def aggregate_type(self) -> str:
        return "PERSON"
