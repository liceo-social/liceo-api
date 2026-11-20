from abc import ABC, abstractmethod

from liceo.infra.domain.vo import Paged

from ..application import dtos
from ..domain import entities, vo


class ProjectService(ABC):
    @abstractmethod
    def load(self, project_id: vo.ProjectId) -> entities.Project | None:
        pass

    @abstractmethod
    def filter_projects(self, dto: dtos.FilterProjectsDTO) -> Paged[entities.Project]:
        pass

    @abstractmethod
    def create_project(self, dto: dtos.CreateProjectDTO) -> entities.Project:
        pass

    @abstractmethod
    def add_cycle(self, dto: dtos.AddProjectCycleDTO) -> vo.ProjectCycleId:
        pass

    @abstractmethod
    def load_cycle(self, id: vo.ProjectCycleId)-> vo.ProjectCycle:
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
    def add_multiple_members(
        self, dto: dtos.AddMultipleMembersDTO
    ) -> list[vo.ProjectCycleMember]:
        pass

    @abstractmethod
    def add_new_member_to_projects(
        self, dto: dtos.AddMemberToProjectsDTO
    ) -> list[vo.ProjectCycleMember]:
        pass

    @abstractmethod
    def remove_members_from_project(
        self, dto: dtos.RemoveMembersFromProjectDTO
    ) -> list[vo.ProjectCycleMember]:
        pass

    def remove_coordinators_from_project(
        self, dto: dtos.RemoveCoordinatorsFromProjectDTO
    ) -> list[vo.ProjectCoordinator]:
        pass
