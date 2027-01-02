from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime

from liceo.infra.domain.vo import Paged, Pagination

from ..application import dtos
from ..domain import entities, vo


@dataclass
class BasicDetailsInput:
    name: str
    surname: str
    alias: str | None
    birthdate: datetime
    sex: str
    genre: str
    responsible: str


@dataclass
class CreatePersonInput(BasicDetailsInput):
    # official id
    official_id_type: str | None
    official_id_value: str | None
    official_id_expiration_date: datetime | None
    # emergency contact
    emergency_contact_name: str | None
    emergency_contact_type: str
    emergency_contact_value: str
    emergency_contact_relationship: str
    emergency_contact_notes: str | None
    # projects
    projects: list[str]
    # user
    created_by: str
    # enrollment
    enrolled_at: datetime


@dataclass
class FilterPeopleInput:
    name: str | None = field(default=None)
    surname: str | None = field(default=None)
    alias: str | None = field(default=None)
    include_inactive: bool | None = field(default=None)
    projects: list[str] = field(default_factory=list)
    responsibles: list[str] = field(default_factory=list)
    pagination: Pagination = field(default_factory=Pagination)
    sex: vo.Sex | None = field(default=None)
    genre: vo.Genre | None = field(default=None)
    age_from: int | None = field(default=None)
    age_to: int | None = field(default=None)


@dataclass
class ChangePersonPhotoInput:
    person_id: str
    filetype: str
    filename: str
    content: bytes
    changed_by: str


@dataclass
class UpdateBasicDetailsInput(BasicDetailsInput):
    person_id: str
    updated_by: str


@dataclass
class PhotoDownloadInput:
    person_id: str
    downloaded_by: str


@dataclass
class AddContactInput:
    person_id: str
    added_by: str
    name: str | None
    type: str
    is_emergency: bool
    relationship: str
    value: str
    notes: str | None


@dataclass
class UpdateContactInput:
    person_id: str
    contact_id: str
    updated_by: str
    name: str | None
    type: str
    is_emergency: bool
    relationship: str
    value: str
    notes: str | None


@dataclass
class DeleteContactInput:
    person_id: vo.PersonId
    contact_id: vo.ContactId
    deleted_by: vo.UserId


@dataclass
class GetContactInput:
    person_id: vo.PersonId
    contact_id: vo.ContactId


@dataclass
class ChangeEmergencyContactInput:
    person_id: vo.PersonId
    contact_id: vo.ContactId
    changed_by: vo.UserId


class BaseNationalityFields:
    starts_at: datetime
    ends_at: datetime
    country_name: str
    country_code: str
    type: str
    notes: str | None
    use_birth_date: bool | None


@dataclass
class AddNationalityInput(BaseNationalityFields):
    person_id: vo.PersonId
    added_by: vo.UserId
    country_code: str
    country_name: str
    type: str
    use_birth_date: bool | None
    start_at: datetime
    ends_at: datetime | None


@dataclass
class UpdateNationalityInput(BaseNationalityFields):
    person_id: vo.PersonId
    nationality_id: vo.NationalityId
    updated_by: vo.UserId
    country_code: str
    country_name: str
    type: str
    use_birth_date: bool | None
    start_at: datetime
    ends_at: datetime | None


@dataclass
class GetNationalityInput:
    person_id: vo.PersonId
    nationality_id: vo.NationalityId


@dataclass
class DeleteNationalityInput:
    person_id: vo.PersonId
    deleted_by: vo.UserId
    nationality_id: vo.NationalityId


class PersonService(ABC):
    @abstractmethod
    def load_person(self, id: vo.PersonId) -> entities.Person | None:
        pass

    @abstractmethod
    def filter_people(self, input: FilterPeopleInput) -> Paged[dtos.PersonDTO]:
        pass

    @abstractmethod
    def save_person(self, input: CreatePersonInput) -> entities.Person | None:
        pass

    @abstractmethod
    def change_person_photo(self, input: ChangePersonPhotoInput) -> entities.Person:
        pass

    @abstractmethod
    def update_basic_details(
        self, input: UpdateBasicDetailsInput
    ) -> entities.Person | None:
        pass

    @abstractmethod
    def download_photo(self, input: PhotoDownloadInput) -> vo.File | None:
        pass

    @abstractmethod
    def get_person_contacts(self, id: vo.PersonId) -> list[vo.Contact]:
        pass

    @abstractmethod
    def get_person_contact(self, input: GetContactInput) -> vo.Contact:
        pass

    @abstractmethod
    def delete_person_contact(self, input: DeleteContactInput) -> vo.Contact:
        pass

    @abstractmethod
    def add_person_contact(self, input: AddContactInput) -> vo.ContactId:
        pass

    @abstractmethod
    def update_person_contact(self, input: UpdateContactInput) -> vo.ContactId:
        pass

    @abstractmethod
    def change_person_emergency_contact(
        self, input: ChangeEmergencyContactInput
    ) -> vo.ContactId:
        pass

    @abstractmethod
    def get_person_nationalities(self, person_id: vo.PersonId) -> list[vo.Nationality]:
        pass

    @abstractmethod
    def add_nationality(self, input: AddNationalityInput) -> vo.NationalityId:
        pass

    @abstractmethod
    def get_nationality(self, input: GetNationalityInput) -> vo.Nationality:
        pass

    @abstractmethod
    def update_nationality(self, input: UpdateNationalityInput) -> vo.NationalityId:
        pass

    @abstractmethod
    def delete_nationality(self, input: DeleteNationalityInput) -> vo.NationalityId:
        pass
