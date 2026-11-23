from abc import ABC, abstractmethod

from liceo.infra.domain.vo import Paged, Pagination

from ..domain import entities, vo


class ProjectRepository(ABC):
    @abstractmethod
    def generate_id(self) -> vo.ProjectId:
        pass

    @abstractmethod
    def find_project_by_id(self, id: str) -> entities.Project | None:
        pass

    @abstractmethod
    def save_project(self, project: entities.Project) -> entities.Project:
        pass

    @abstractmethod
    def filter_projects_by_name(
        self, name: str | None, pagination: Pagination
    ) -> Paged[entities.Project]:
        pass

    @abstractmethod
    def add_coordinators_to_project(
        self, coordinators: list[vo.ProjectCoordinator]
    ) -> list[vo.ProjectCoordinator]:
        pass

    @abstractmethod
    def mark_updated(self, project: entities.Project) -> entities.Project:
        pass

    @abstractmethod
    def find_all_coordinators_by_project_ids(
        self, project_ids: list[str]
    ) -> Paged[vo.ProjectCoordinator]:
        pass

    @abstractmethod
    def is_coordinator_in_projects(
        self, coordinator_id: str, project_ids: list[str]
    ) -> bool:
        pass

    @abstractmethod
    def add_cycle(
        self, project_id: str, name: str, added_by: str, is_active: bool
    ) -> vo.ProjectCycleId:
        pass

    @abstractmethod
    def update_cycles_to_not_active(self, project_id: str) -> int:
        pass

    @abstractmethod
    def load_cycle(self, id: str) -> vo.ProjectCycle | None:
        pass

    @abstractmethod
    def add_members_to_cycle(
        self,
        project_id: str,
        cycle_id: str,
        ids: list[vo.ProjectCycleMemberId],
        added_by: str,
    ) -> list[vo.ProjectCycleMemberId]:
        pass

    @abstractmethod
    def remove_members_from_cycle(
        self, project_id: str, cycle_id: str, ids: list[str], removed_by: str
    ) -> list[vo.ProjectCycleMember]:
        pass

    def remove_coordinators_from_project(
        self, project_id: str, coordinator_ids: list[str], removed_by: str
    ) -> list[vo.ProjectCoordinator]:
        pass
