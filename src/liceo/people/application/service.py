from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime

from liceo.infra.domain.vo import Paged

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
    emergency_contact_type: str
    emergency_contact_value: str
    emergency_contact_relationship: str
    emergency_contact_notes: str | None
    # projects
    projects: list[str]
    # user
    created_by: str


class PersonService(ABC):
    @abstractmethod
    def filter_people(self, dto: dtos.FilterPeopleDTO) -> Paged[dtos.PersonDTO]:
        pass

    @abstractmethod
    def save_person(self, input: CreatePersonInput) -> entities.Person | None:
        pass

    @abstractmethod
    def change_person_photo(self, dto: dtos.ChangePersonPhotoDTO) -> entities.Person:
        pass

    @abstractmethod
    def update_basic_details(
        self, dto: dtos.UpdateBasicDetailsDTO
    ) -> entities.Person | None:
        pass

    @abstractmethod
    def download_photo(self, dto: dtos.PhotoDownloadDTO) -> vo.File | None:
        pass
