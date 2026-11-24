from abc import ABC, abstractmethod
from dataclasses import dataclass, field

from liceo.infra.domain.vo import Paged, Pagination

from ..application import dtos
from ..domain import entities, vo


@dataclass
class FilterProjectsInput:
    name: str | None = field(default=None)
    pagination: Pagination | None = field(default_factory=Pagination)


@dataclass
class CreateProjectInput:
    name: str
    description: str
    created_by: str


@dataclass
class AddProjectCycleInput:
    name: str | None
    project_id: str
    added_by: str
    is_active: bool = False


@dataclass
class AddMultipleCoordinatorsInput:
    project_id: str
    user_ids: list[str]
    added_by: str
    is_owner: bool = False


@dataclass
class FindAllProjectCoordinatorsInput:
    project_ids: list[str]

    def get_project_ids_as_vo(self):
        return [vo.ProjectId(id) for id in self.project_ids]


class ProjectService(ABC):
    @abstractmethod
    def load(self, project_id: vo.ProjectId) -> entities.Project | None:
        pass

    @abstractmethod
    def filter_projects(self, input: FilterProjectsInput) -> Paged[entities.Project]:
        pass

    @abstractmethod
    def create_project(self, input: CreateProjectInput) -> entities.Project:
        pass

    @abstractmethod
    def add_cycle(self, input: AddProjectCycleInput) -> vo.ProjectCycleId:
        pass

    @abstractmethod
    def load_cycle(self, id: vo.ProjectCycleId) -> vo.ProjectCycle:
        pass

    @abstractmethod
    def add_multiple_coordinators(
        self, input: AddMultipleCoordinatorsInput
    ) -> list[vo.ProjectCoordinator]:
        pass

    @abstractmethod
    def find_all_coordinators_by_project_ids(
        self, input: FindAllProjectCoordinatorsInput
    ) -> Paged[vo.ProjectCoordinator]:
        pass

    @abstractmethod
    def is_coordinator_in_projects(self, dto: dtos.IsCoordinatorInProjectsDTO) -> bool:
        pass

    @abstractmethod
    def add_members(self, dto: dtos.AddMembersDTO) -> list[vo.ProjectCycleMember]:
        pass

    @abstractmethod
    def add_person_to_projects(
        self, dto: dtos.AddPersonToProjectsDTO
    ) -> list[vo.ProjectCycleMember]:
        pass

    @abstractmethod
    def remove_members(
        self, dto: dtos.RemoveMembersFromProjectDTO
    ) -> list[vo.ProjectCycleMember]:
        pass

    def remove_coordinators_from_project(
        self, dto: dtos.RemoveCoordinatorsFromProjectDTO
    ) -> list[vo.ProjectCoordinator]:
        pass
