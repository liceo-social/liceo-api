from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Iterator

from liceo.labs.sherlock.domain.entities import AggregateId


@dataclass
class PersonId(AggregateId):
    id: str


@dataclass
class UserId(AggregateId):
    id: str


@dataclass
class ProjectId(AggregateId):
    id: str


class ContactType(Enum):
    PHONE = "PHONE"
    MOBILE = "MOBILE"
    EMAIL = "EMAIL"
    SOCIAL = "SOCIAL"
    OTHER = "OTHER"


class ContactRelationship(Enum):
    FAMILY = "FAMILY"
    COUPLE = "COUPLE"
    FRIEND = "FRIEND"
    OWN = "OWN"
    OTHER = "OTHER"


@dataclass(frozen=True)
class ContactId:
    id: str


@dataclass
class Contact:
    id: ContactId | None
    person_id: PersonId | None
    name: str | None
    type: ContactType
    is_emergency: bool
    relationship: ContactRelationship
    value: str
    notes: str | None
    created_by: UserId
    created_at: datetime


@dataclass
class PersonIdentificationId(AggregateId):
    id: str


class IdentificationType(Enum):
    NATIONAL_ID = "NATIONAL_ID"
    PASSPORT = "PASSPORT"
    HEALTH_ID = "HEALTH_ID"
    OTHER = "OTHER"


@dataclass
class Identification:
    type: str
    value: str
    expiration_date: datetime | None


class Sex(Enum):
    MALE = "MALE"
    FEMALE = "FEMALE"


class Genre(Enum):
    HETERO = "HETERO"
    NO_BINARY = "NO_BINARY"
    LESBIAN = "LESBIAN"
    GAY = "GAY"
    TRANS = "TRANS"
    BISEXUAL = "BISEXUAL"
    INTERSEXUAL = "INTERSEXUAL"
    PLUS = "PLUS"
    UNDEFINED = "UNDEFINED"


@dataclass
class PhotoId(AggregateId):
    id: str


@dataclass
class PersonFile:
    id: str
    filename: str
    path: str
    person_id: PersonId
    created_by: UserId


@dataclass
class Responsible:
    id: UserId
    full_name: str | None = field(default=None)


@dataclass
class BasicDetails:
    name: str
    surname: str
    alias: str | None
    birthdate: datetime
    sex: Sex
    genre: Genre
    responsible: Responsible


@dataclass
class BasicDetailsFields:
    name: str
    surname: str
    alias: str | None
    birthdate: datetime
    sex: Sex
    genre: Genre
    responsible: UserId


@dataclass
class UserId(AggregateId):
    id: str


@dataclass
class PersonId(AggregateId):
    id: str


@dataclass
class UserId(AggregateId):
    id: str


@dataclass
class PersonId(AggregateId):
    id: str


@dataclass
class File:
    data: Iterator[bytes]
    content_type: str


@dataclass
class FileMetadata:
    id: str
    path: str
    filetype: str


@dataclass
class EnrollmentId:
    id: str


@dataclass
class Enrollment:
    enrolled_at: datetime
    enrolled_by: UserId
    disenrolled_at: datetime | None
    disenrolled_by: UserId | None
    disenrolled_approved_by: UserId | None
    disenrolled_code: str | None
    disenrolled_notes: str | None


@dataclass(frozen=True)
class NationalityId:
    id: str


@dataclass
class Nationality:
    id: NationalityId
    person_id: PersonId
    country_code: str
    country_name: str
    type: str
    notes: str | None
    start_at: datetime
    ends_at: datetime
