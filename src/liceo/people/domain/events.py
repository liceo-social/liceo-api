from dataclasses import dataclass
from datetime import datetime

from liceo.labs.sherlock.domain.entities import AggregateEvent

from ..domain import vo, constants


@dataclass(kw_only=True)
class PersonCreated(AggregateEvent, vo.BasicDetailsFields):
    event_type: str = constants.PERSON_CREATED
    main_id: vo.Identification | None
    emergency_contact: vo.Contact
    projects: list[vo.ProjectId]
    responsible: vo.UserId
    created_by: vo.UserId


@dataclass(kw_only=True)
class PersonEnrolled(AggregateEvent):
    event_type: str = constants.PERSON_ENROLLED
    person_id: vo.PersonId
    enrolled_by: vo.UserId
    enrolled_at: datetime


@dataclass(kw_only=True)
class PhotoChanged(AggregateEvent):
    event_type: str = constants.PERSON_PHOTO_ADDED
    photo: vo.PhotoId
    changed_by: vo.UserId


@dataclass(kw_only=True)
class BasicDetailsUpdated(AggregateEvent, vo.BasicDetailsFields):
    event_type: str = constants.BASIC_DETAILS_UPDATED
    updated_by: vo.UserId


@dataclass(kw_only=True)
class ContactAdded(AggregateEvent):
    event_type: str = constants.CONTACT_ADDED
    id: vo.ContactId
    name: str
    type: vo.ContactType
    relatioship: vo.ContactRelationship
    is_emergency: bool
    value: str
    notes: str | None
    added_by: vo.UserId


@dataclass(kw_only=True)
class ContactDeleted(AggregateEvent):
    event_type: str = constants.CONTACT_DELETED
    contact_id: vo.ContactId
    deleted_by: vo.UserId


@dataclass(kw_only=True)
class ContactUpdated(AggregateEvent):
    event_type: str = constants.CONTACT_UPDATED
    updated_by: vo.UserId
    contact_id: vo.ContactId
    name: str
    type: vo.ContactType
    relationship: vo.ContactRelationship
    is_emergency: bool
    notes: str | None
    value: str


@dataclass(kw_only=True)
class EmergencyContactChanged(AggregateEvent):
    event_type: str = constants.CONTACT_EMERGENCY_CHANGED
    changed_by: vo.UserId
    previous_emergency_contact: vo.ContactId
    new_emergency_contact: vo.ContactId


@dataclass(kw_only=True)
class NationalityAdded(AggregateEvent):
    event_type: str = constants.NATIONALITY_ADDED
    added_by: vo.UserId
    id: vo.NationalityId
    country_code: str
    country_name: str
    type: str
    notes: str | None
    start_at: datetime
    ends_at: datetime


@dataclass(kw_only=True)
class NationalityUpdated(AggregateEvent):
    event_type: str = constants.NATIONALITY_UPDATED
    updated_by: vo.UserId
    id: vo.NationalityId
    country_code: str
    country_name: str
    type: str
    start_at: datetime
    ends_at: datetime


@dataclass(kw_only=True)
class NationalityDeleted(AggregateEvent):
    event_type: str = constants.NATIONALITY_DELETED
    nationality_id: vo.NationalityId
    deleted_by: vo.UserId
