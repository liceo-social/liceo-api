from abc import ABC, abstractmethod

from liceo.infra.domain.vo import Paged

from ..application import dtos
from ..domain import entities, vo


class PersonService(ABC):
    @abstractmethod
    def filter_people(self, dto: dtos.FilterPeopleDTO) -> Paged[dtos.PersonDTO]:
        pass

    @abstractmethod
    def save_person(self, dto: dtos.CreatePersonDTO) -> entities.Person | None:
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
