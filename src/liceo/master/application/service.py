from abc import ABC, abstractmethod

from ..domain import vo


class MasterService(ABC):
    @abstractmethod
    def list_countries(self) -> list[vo.Option]:
        pass

    @abstractmethod
    def list_contact_types(self) -> list[vo.Option]:
        pass

    @abstractmethod
    def list_genres(self) -> list[vo.Option]:
        pass

    @abstractmethod
    def list_nationality_types(self) -> list[vo.Option]:
        pass

    @abstractmethod
    def list_relationship_types(self) -> list[vo.Option]:
        pass

    @abstractmethod
    def list_sex(self) -> list[vo.Option]:
        pass
