from abc import ABC, abstractmethod
from datetime import datetime

from liceo.infra.domain.vo import Paged

from ..application import dtos
from ..domain import entities, vo


class PersonRepository(ABC):
    @abstractmethod
    def load(self, id: vo.PersonId) -> entities.Person | None:
        pass

    @abstractmethod
    def generate_person_id(self) -> vo.PersonId:
        pass

    @abstractmethod
    def generate_person_file_id(self) -> vo.PhotoId:
        pass

    @abstractmethod
    def save_person(self, person: entities.Person) -> entities.Person | None:
        pass

    @abstractmethod
    def filter_people(self, filter: dtos.FilterPeopleDTO) -> Paged[dtos.PersonDTO]:
        pass

    @abstractmethod
    def add_person_file(self, dto: dtos.AddPersonFileDTO) -> vo.PersonFile:
        pass

    @abstractmethod
    def generate_identification_id(self) -> vo.PersonIdentificationId:
        pass

    @abstractmethod
    def save_person_identification(
        self, identification: dtos.CreatePersonIdentificationDTO
    ) -> vo.PersonIdentificationId | None:
        pass

    @abstractmethod
    def generate_contact_id(self) -> vo.ContactId:
        pass

    @abstractmethod
    def save_person_contact(self, contact: vo.Contact) -> vo.ContactId | None:
        pass

    @abstractmethod
    def update_person_photo(
        self, version: int, person_id: str, photo_id: str
    ) -> vo.PersonId:
        pass

    @abstractmethod
    def update_person_basic_details(self, person: entities.Person) -> entities.Person:
        pass

    @abstractmethod
    def find_person_photo(self, person_id: str) -> vo.FileMetadata | None:
        pass

    @abstractmethod
    def generate_enrollment_id(self) -> vo.EnrollmentId:
        pass

    @abstractmethod
    def save_person_enrollment(
        self, person: entities.Person, enrollment: vo.Enrollment
    ) -> vo.Enrollment:
        pass

    @abstractmethod
    def find_all_contacts_by_person(self, person_id: vo.PersonId) -> list[vo.Contact]:
        pass

    @abstractmethod
    def find_contact_by_person_and_id(
        self, person_id: str, contact_id: str
    ) -> vo.Contact | None:
        pass

    @abstractmethod
    def delete_person_contact(
        self, person_id: vo.PersonId, contact_id: vo.ContactId
    ) -> vo.ContactId:
        pass

    @abstractmethod
    def update_person_metadata(self, person: entities.Person) -> entities.Person:
        pass

    @abstractmethod
    def generate_nationality_id(self) -> vo.NationalityId:
        pass

    @abstractmethod
    def find_nationality_by_person_and_id(
        self, person_id: vo.PersonId, nationality_id: vo.NationalityId
    ) -> vo.Nationality | None:
        pass

    @abstractmethod
    def find_all_nationalities_by_person(
        self, person_id: vo.PersonId
    ) -> list[vo.Nationality]:
        pass

    @abstractmethod
    def save_nationality(
        self, nationality: vo.Nationality, produced_by: vo.UserId
    ) -> vo.NationalityId:
        pass

    @abstractmethod
    def delete_person_nationality(
        self, nationality: vo.Nationality
    ) -> vo.NationalityId:
        pass
