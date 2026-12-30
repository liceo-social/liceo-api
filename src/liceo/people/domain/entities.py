from dataclasses import dataclass, field
from datetime import datetime

from liceo.infra.domain.entities import AuditableAggregate
from liceo.infra.domain.error import ValidationError
from liceo.labs.sherlock.domain.entities import AggregateEvent

from ..domain import checks, errors, vo


@dataclass(init=False)
class Person(AuditableAggregate[vo.PersonId, vo.UserId]):
    @dataclass
    class CreatePersonCommand(vo.BasicDetailsFields):
        id: vo.PersonId
        main_id: vo.Identification | None
        emergency_contact: vo.Contact
        projects: list[vo.ProjectId]
        is_responsible_from_projects: bool
        created_by: vo.UserId
        enrolled_at: datetime

        def has_projects(self) -> bool:
            return self.projects is not None and len(self.projects) > 0

    @dataclass(kw_only=True)
    class PersonCreated(AggregateEvent, vo.BasicDetailsFields):
        event_type: str = "PERSON_CREATED"
        main_id: vo.Identification | None
        emergency_contact: vo.Contact
        projects: list[vo.ProjectId]
        responsible: vo.UserId
        created_by: vo.UserId

        def handle(self, aggregate: "Person"):
            aggregate.mark_created_by(self.created_by)
            aggregate.basic_details = vo.BasicDetailsFields(
                name=self.name,
                surname=self.surname,
                alias=self.alias,
                birthdate=self.birthdate,
                sex=self.sex,
                genre=self.genre,
                responsible=vo.Responsible(id=self.responsible),
            )
            self.emergency_contact.person_id = aggregate.id
            aggregate.contacts.append(self.emergency_contact)
            aggregate.main_id = self.main_id

            for project_id in self.projects:
                aggregate.projects.append(project_id)

    @dataclass(kw_only=True)
    class PersonEnrolled(AggregateEvent):
        event_type: str = "PERSON_ENROLLED"
        person_id: vo.PersonId
        enrolled_by: vo.UserId
        enrolled_at: datetime

        def handle(self, aggregate: "Person"):
            aggregate.enrollment = vo.Enrollment(
                enrolled_at=self.enrolled_at,
                enrolled_by=self.enrolled_by,
                disenrolled_at=None,
                disenrolled_by=None,
                disenrolled_approved_by=None,
                disenrolled_code=None,
                disenrolled_notes=None,
            )

    @dataclass
    class ChangePhotoCommand:
        photo: vo.PhotoId
        changed_by: vo.UserId

    @dataclass(kw_only=True)
    class PhotoChanged(AggregateEvent):
        event_type: str = "PERSON_PHOTO_ADDED"
        photo: vo.PhotoId
        changed_by: vo.UserId

        def handle(self, aggregate: "Person"):
            aggregate.mark_updated_by(self.changed_by)
            aggregate.photo = self.photo

    @dataclass
    class UpdateBasicDetailsCommand(vo.BasicDetailsFields):
        updated_by: vo.UserId

    @dataclass(kw_only=True)
    class BasicDetailsUpdated(AggregateEvent, vo.BasicDetailsFields):
        event_type: str = "BASIC_DETAILS_UPDATED"
        updated_by: vo.UserId

        def handle(self, aggregate: "Person"):
            aggregate.mark_updated_by(self.updated_by)
            aggregate.basic_details = vo.BasicDetailsFields(
                name=self.name,
                surname=self.surname,
                alias=self.alias,
                birthdate=self.birthdate,
                sex=self.sex,
                genre=self.genre,
                responsible=vo.Responsible(id=self.responsible),
            )

    @dataclass
    class AddContactCommand:
        added_by: vo.UserId
        id: vo.ContactId
        name: str | None
        type: vo.ContactType
        is_emergency: bool
        relationship: vo.ContactRelationship
        value: str
        notes: str | None

    @dataclass(kw_only=True)
    class ContactAdded(AggregateEvent):
        event_type: str = "CONTACT_ADDED"
        id: vo.ContactId
        name: str
        type: vo.ContactType
        relatioship: vo.ContactRelationship
        is_emergency: bool
        value: str
        notes: str | None
        added_by: vo.UserId

        def handle(self, aggregate: "Person"):
            aggregate.contacts.append(
                vo.Contact(
                    id=self.id,
                    person_id=aggregate.id,
                    name=self.name,
                    type=self.type,
                    is_emergency=self.is_emergency,
                    relationship=self.relatioship,
                    value=self.value,
                    notes=self.notes,
                    created_by=self.added_by,
                    created_at=datetime.now(),
                )
            )

    @dataclass
    class DeleteContactCommand:
        contact_id: vo.ContactId
        deleted_by: vo.UserId

    @dataclass(kw_only=True)
    class ContactDeleted(AggregateEvent):
        event_type: str = "CONTACT_DELETED"
        contact_id: vo.ContactId
        deleted_by: vo.UserId

        def handle(self, aggregate: "Person"):
            aggregate.mark_updated_by(self.deleted_by)
            contact_to_delete = aggregate._find_contact_by_id(self.contact_id)

            if contact_to_delete:
                aggregate.contacts.remove(contact_to_delete)

    @dataclass
    class UpdateContactCommand:
        contact_id: vo.ContactId
        name: str
        type: vo.ContactType
        relationship: vo.ContactRelationship
        is_emergency: bool
        notes: str | None
        value: str
        updated_by: vo.UserId

    @dataclass(kw_only=True)
    class ContactUpdated(AggregateEvent):
        event_type: str = "CONTACT_UPDATED"
        updated_by: vo.UserId
        contact_id: vo.ContactId
        name: str
        type: vo.ContactType
        relationship: vo.ContactRelationship
        is_emergency: bool
        notes: str | None
        value: str

        def handle(self, aggregate: "Person"):
            aggregate.mark_updated_by(self.updated_by)
            updated = aggregate._find_contact_by_id(self.contact_id)
            updated.name = self.name
            updated.value = self.value
            updated.type = self.type
            updated.relationship = self.relationship
            updated.notes = self.notes
            updated.is_emergency = self.is_emergency

    @dataclass
    class ChangeEmergencyContactCommand:
        changed_by: vo.UserId
        new_emergency_contact: vo.ContactId

    @dataclass(kw_only=True)
    class EmergencyContactChanged(AggregateEvent):
        event_type: str = "CONTACT_EMERGENCY_CHANGED"
        changed_by: vo.UserId
        previous_emergency_contact: vo.ContactId
        new_emergency_contact: vo.ContactId

        def handle(self, aggregate: "Person"):
            aggregate.mark_updated_by(self.changed_by)
            if self.previous_emergency_contact:
                aggregate._find_contact_by_id(
                    self.previous_emergency_contact
                ).is_emergency = False
            aggregate._find_contact_by_id(self.new_emergency_contact).is_emergency = (
                True
            )

    @dataclass
    class AddNationalityCommand:
        added_by: vo.UserId
        id: vo.NationalityId
        country_code: str
        country_name: str
        type: str
        use_birth_date: bool | None
        start_at: datetime | None
        ends_at: datetime

    @dataclass(kw_only=True)
    class NationalityAdded(AggregateEvent):
        event_type: str = "NATIONALITY_ADDED"
        added_by: vo.UserId
        id: vo.NationalityId
        country_code: str
        country_name: str
        type: str
        start_at: datetime
        ends_at: datetime

        def handle(self, aggregate: "Person"):
            aggregate.mark_updated_by(self.added_by)
            aggregate.nationalities.append(
                vo.Nationality(
                    id=self.id,
                    person_id=aggregate.id,
                    country_code=self.country_code,
                    country_name=self.country_name,
                    type=self.type,
                    start_at=self.start_at,
                    ends_at=self.ends_at,
                )
            )

    @dataclass
    class UpdateNationalityCommand:
        updated_by: vo.UserId
        id: vo.NationalityId
        country_code: str
        country_name: str
        type: str
        use_birth_date: bool | None
        start_at: datetime | None
        ends_at: datetime

    @dataclass(kw_only=True)
    class NationalityUpdated(AggregateEvent):
        event_type: str = "NATIONALITY_UPDATED"
        updated_by: vo.UserId
        id: vo.NationalityId
        country_code: str
        country_name: str
        type: str
        start_at: datetime
        ends_at: datetime

        def handle(self, aggregate: "Person"):
            aggregate.mark_updated_by(self.updated_by)
            nationality = aggregate._find_nationality_by_id(self.id)
            nationality.country_code = self.country_code
            nationality.country_name = self.country_name
            nationality.type = self.type
            nationality.start_at = self.start_at
            nationality.ends_at = self.ends_at

    enrollment: vo.Enrollment
    basic_details: vo.BasicDetails
    photo: vo.PhotoId
    main_id: vo.Identification | None = field(default=None)
    contacts: list[vo.Contact] = field(default_factory=list)
    projects: list[vo.ProjectId] = field(default_factory=list)
    nationalities: list[vo.Nationality] = field(default_factory=list)

    def __init__(self, id: vo.PersonId, version: int = 0):
        super().__init__(id)
        self._version = version
        self.projects = []
        self.contacts = []
        self.nationalities = []
        self.main_id = None

    @staticmethod
    def create(cmd: CreatePersonCommand):
        checks.check_basic_details(cmd)

        if not cmd.has_projects():
            raise ValidationError(field="projects")

        if not cmd.is_responsible_from_projects:
            raise ValidationError(field="responsible.not_coordinator")

        if not cmd.emergency_contact:
            raise ValidationError(field="emergency_contact")

        if not cmd.enrolled_at:
            raise ValidationError(field="enrolled_at")

        person = Person(cmd.id).append(
            Person.PersonCreated(
                event_by=cmd.created_by,
                created_by=cmd.created_by,
                name=cmd.name,
                surname=cmd.surname,
                alias=cmd.alias,
                birthdate=cmd.birthdate,
                sex=cmd.sex,
                genre=cmd.genre,
                main_id=cmd.main_id,
                emergency_contact=cmd.emergency_contact,
                responsible=cmd.responsible,
                projects=cmd.projects,
            )
        )

        return person.append(
            Person.PersonEnrolled(
                event_by=cmd.created_by,
                person_id=person.id,
                enrolled_by=cmd.created_by,
                enrolled_at=cmd.enrolled_at,
            )
        )

    def change_photo(self, cmd: ChangePhotoCommand):
        return self.append(
            Person.PhotoChanged(
                event_by=cmd.changed_by, changed_by=cmd.changed_by, photo=cmd.photo
            )
        )

    def update_basic_details(self, cmd: UpdateBasicDetailsCommand):
        checks.check_basic_details(cmd)

        if not cmd.responsible:
            raise ValidationError(field="responsible")

        return self.append(
            Person.BasicDetailsUpdated(
                name=cmd.name,
                surname=cmd.surname,
                alias=cmd.alias,
                birthdate=cmd.birthdate,
                sex=cmd.sex,
                genre=cmd.genre,
                responsible=cmd.responsible,
                updated_by=cmd.updated_by,
                event_by=cmd.updated_by,
            )
        )

    def _find_contact_by_id(self, id: vo.ContactId) -> vo.Contact | None:
        for contact in self.contacts:
            if contact.id == id:
                return contact

        return None

    def add_contact(self, cmd: AddContactCommand):
        if cmd.relationship != vo.ContactRelationship.OWN and not cmd.name:
            raise ValidationError("name")

        person = self.append(
            Person.ContactAdded(
                id=cmd.id,
                name=cmd.name,
                is_emergency=cmd.is_emergency,
                type=cmd.type,
                relatioship=cmd.relationship,
                value=cmd.value,
                notes=cmd.notes,
                event_by=cmd.added_by,
                added_by=cmd.added_by,
            )
        )

        if cmd.is_emergency:
            previous_emergency_contact = self.emergency_contact
            for contact in self.contacts:
                contact.is_emergency = False

            person = self.append(
                Person.EmergencyContactChanged(
                    changed_by=cmd.added_by,
                    new_emergency_contact=cmd.id,
                    previous_emergency_contact=previous_emergency_contact.id,
                    event_by=cmd.added_by,
                )
            )

        return person

    def delete_contact(self, cmd: DeleteContactCommand):
        contact_to_delete = self._find_contact_by_id(cmd.contact_id)

        if not contact_to_delete:
            raise errors.ContactNotFound()

        if len(self.contacts) == 1:
            raise errors.ThereMustBeAtLeastOneContact()

        if len(self.contacts) > 1 and contact_to_delete.is_emergency:
            raise errors.CantDeleteEmergencyContact()

        return self.append(
            self.ContactDeleted(
                contact_id=cmd.contact_id,
                deleted_by=cmd.deleted_by,
                event_by=cmd.deleted_by,
            )
        )

    def update_contact(self, cmd: UpdateContactCommand):
        contact_to_update = self._find_contact_by_id(cmd.contact_id)

        if not contact_to_update:
            raise errors.ContactNotFound()

        person = self.append(
            Person.ContactUpdated(
                contact_id=cmd.contact_id,
                name=cmd.name,
                value=cmd.value,
                type=cmd.type,
                relationship=cmd.relationship,
                is_emergency=cmd.is_emergency,
                notes=cmd.notes,
                event_by=cmd.updated_by,
                updated_by=cmd.updated_by,
            )
        )

        if cmd.is_emergency:
            previous_emergency_contact = self.emergency_contact
            for contact in self.contacts:
                contact.is_emergency = False

            person = self.append(
                Person.EmergencyContactChanged(
                    changed_by=cmd.updated_by,
                    new_emergency_contact=cmd.contact_id,
                    previous_emergency_contact=previous_emergency_contact.id,
                    event_by=cmd.updated_by,
                )
            )

        return person

    def change_emergency_contact(self, cmd: ChangeEmergencyContactCommand):
        current_emergency_contact_id = self.emergency_contact.id
        contact_to_update = self._find_contact_by_id(cmd.new_emergency_contact)

        if not contact_to_update:
            raise errors.ContactNotFound()

        return self.append(
            Person.EmergencyContactChanged(
                changed_by=cmd.changed_by,
                event_by=cmd.changed_by,
                previous_emergency_contact=current_emergency_contact_id,
                new_emergency_contact=contact_to_update.id,
            )
        )

    def _find_nationality_by_id(self, id: vo.NationalityId) -> vo.Nationality | None:
        for nationality in self.nationalities:
            if nationality.id == id:
                return nationality

    def add_nationality(self, cmd: AddNationalityCommand):
        starts_at = self.basic_details.birthdate if cmd.use_birth_date else cmd.start_at

        if not starts_at:
            raise

        return self.append(
            self.NationalityAdded(
                start_at=starts_at,
                ends_at=cmd.ends_at,
                added_by=cmd.added_by,
                country_name=cmd.country_name,
                country_code=cmd.country_code,
                type=cmd.type,
                event_by=cmd.added_by,
            )
        )

    def update_nationality(self, cmd: UpdateNationalityCommand):
        starts_at = self.basic_details.birthdate if cmd.use_birth_date else cmd.start_at

        if not starts_at:
            raise

        return self.append(
            self.NationalityUpdated(
                start_at=starts_at,
                ends_at=cmd.ends_at,
                country_name=cmd.country_name,
                country_code=cmd.country_code,
                type=cmd.type,
                updated_by=cmd.updated_by,
                event_by=cmd.updated_by,
            )
        )

    @property
    def active(self) -> bool:
        return self.enrollment.disenrolled_at is not None

    @property
    def emergency_contact(self) -> vo.Contact | None:
        for contact in self.contacts:
            if contact.is_emergency:
                return contact

    @property
    def aggregate_type(self) -> str:
        return "PERSON"
