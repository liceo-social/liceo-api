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


class ProjectService(ABC):
    @abstractmethod
    def load(self, project_id: vo.ProjectId) -> entities.Project | None:
        pass

    @abstractmethod
    def filter_projects(self, dto: FilterProjectsInput) -> Paged[entities.Project]:
        pass

    @abstractmethod
    def create_project(self, dto: CreateProjectInput) -> entities.Project:
        pass

    @abstractmethod
    def add_cycle(self, dto: dtos.AddProjectCycleDTO) -> vo.ProjectCycleId:
        pass

    @abstractmethod
    def load_cycle(self, id: vo.ProjectCycleId) -> vo.ProjectCycle:
        pass

    @abstractmethod
    def add_multiple_coordinators(
        self, dto: dtos.AddMultipleCoordinatorsDTO
    ) -> list[vo.ProjectCoordinator]:
        pass

    @abstractmethod
    def find_all_coordinators_by_project_ids(
        self, dto: dtos.FindAllCoordinatorsByProjectIdsDTO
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
