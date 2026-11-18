from dataclasses import dataclass, field
from datetime import datetime

from liceo.infra.domain.vo import Pagination

from ..domain import vo


@dataclass
class PhotoDTO:
    filename: str
    filetype: str
    content: str


@dataclass
class BasicDetailsDTO:
    name: str
    surname: str
    alias: str | None
    birthdate: datetime
    sex: str
    genre: str
    responsible: str


@dataclass
class CreatePersonDTO(BasicDetailsDTO):
    # official id
    official_id_type: str | None
    official_id_value: str | None
    official_id_expiration_date: datetime | None
    # emergency contact
    emergency_contact_type: str
    emergency_contact_value: str
    emergency_contact_relationship: str
    emergency_contact_notes: str | None
    # projects
    projects: list[str]
    # user
    created_by: str


@dataclass
class FilterPeopleDTO:
    name: str | None = field(default=None)
    projects: list[str] = field(default_factory=list)
    responsibles: list[str] = field(default_factory=list)
    pagination: Pagination = field(default_factory=Pagination)
    sex: vo.Sex | None = field(default=None)
    genre: vo.Genre | None = field(default=None)
    age_from: int | None = field(default=None)
    age_to: int | None = field(default=None)
    active: bool | None = field(default=None)


@dataclass
class UserDTO:
    id: str
    full_name: str


@dataclass
class PersonDTO:
    id: str
    photo: str | None
    full_name: str
    active: bool
    age: int
    created_at: datetime
    created_by: str
    responsible: UserDTO


@dataclass
class AddPersonFileDTO:
    person_id: str
    filename: str
    filetype: str
    path: str
    created_by: str | None = field(default=None)
    created_at: datetime | None = field(default=datetime.now())
    last_updated_by: str | None = field(default=None)
    last_updated_at: datetime | None = field(default=datetime.now())


@dataclass
class CreatePersonIdentificationDTO:
    person_id: str
    type: str
    value: str
    created_by: str
    created_at: datetime
    is_main_id: bool
    expiration_date: datetime | None


@dataclass
class CreatePersonContactDTO:
    person_id: str
    type: str
    value: str
    created_by: str
    is_emergency: bool
    relationship: str
    notes: str | None


@dataclass
class ChangePersonPhotoDTO:
    person_id: str
    filetype: str
    filename: str
    content: bytes
    changed_by: str


@dataclass
class UpdateBasicDetailsDTO(BasicDetailsDTO):
    person_id: str
    updated_by: str


@dataclass
class PhotoDownloadDTO:
    person_id: str
    downloaded_by: str
