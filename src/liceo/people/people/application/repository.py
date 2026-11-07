from abc import ABC, abstractmethod
from ..domain import entities, vo
from ..application import dtos
from .dtos import FilterPeopleDTO, UpsertPeopleImageDTO
from liceo.infra.domain.vo import Paged


class PersonRepository(ABC):
    @abstractmethod
    def generate_id(self) -> vo.PersonId:
        pass

    @abstractmethod
    def save_person(self, person: entities.Person) -> entities.Person | None:
        pass

    @abstractmethod
    def filter_people(self, filter: FilterPeopleDTO) -> Paged[dtos.PersonDTO]:
        pass

class PeopleImagesRepository(ABC):
    @abstractmethod
    def save_person_image(self, dto: UpsertPeopleImageDTO) -> None:
        pass