from abc import ABC, abstractmethod
from . import dtos
from ..domain import entities
from liceo.infra.domain.vo import Paged

class PersonService(ABC):
    @abstractmethod
    def filter_people(self, dto: dtos.FilterPeopleDTO) -> Paged[dtos.PersonDTO]:
        pass

    @abstractmethod
    def save_person(self, dto: dtos.CreatePersonDTO) -> entities.Person | None:
        pass
