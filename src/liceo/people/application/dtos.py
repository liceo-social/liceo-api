from dataclasses import dataclass, field
from datetime import datetime

from liceo.infra.domain.vo import Pagination

from ..domain import vo


@dataclass
class FilterPeopleDTO:
    name: str | None = field(default=None)
    surname: str | None = field(default=None)
    alias: str | None = field(default=None)
    projects: list[str] = field(default_factory=list)
    responsibles: list[str] = field(default_factory=list)
    pagination: Pagination = field(default_factory=Pagination)
    sex: vo.Sex | None = field(default=None)
    genre: vo.Genre | None = field(default=None)
    age_from: int | None = field(default=None)
    age_to: int | None = field(default=None)
    include_inactive: bool | None = field(default=None)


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
    name: str | None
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
