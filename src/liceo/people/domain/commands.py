from dataclasses import dataclass
from datetime import datetime

from . import vo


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


@dataclass
class ChangePhotoCommand:
    photo: vo.PhotoId
    changed_by: vo.UserId


@dataclass
class UpdateBasicDetailsCommand(vo.BasicDetailsFields):
    updated_by: vo.UserId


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


@dataclass
class DeleteContactCommand:
    contact_id: vo.ContactId
    deleted_by: vo.UserId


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


@dataclass
class ChangeEmergencyContactCommand:
    changed_by: vo.UserId
    new_emergency_contact: vo.ContactId


@dataclass
class AddNationalityCommand:
    added_by: vo.UserId
    id: vo.NationalityId
    country_code: str
    country_name: str
    type: str
    notes: str | None
    use_birth_date: bool | None
    start_at: datetime | None
    ends_at: datetime

    def resolve_starts_date(self, default_date: datetime | None):
        return default_date if self.use_birth_date else self.start_at


@dataclass
class UpdateNationalityCommand:
    updated_by: vo.UserId
    id: vo.NationalityId
    country_code: str
    country_name: str
    type: str
    notes: str | None
    use_birth_date: bool | None
    start_at: datetime | None
    ends_at: datetime

    def resolve_starts_date(self, default_date: datetime | None):
        return default_date if self.use_birth_date else self.start_at


@dataclass
class DeleteNationalityCommand:
    nationality_id: vo.NationalityId
    deleted_by: vo.UserId
