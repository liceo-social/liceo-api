from abc import ABC, abstractmethod
from liceo.infra.domain.vo import Pagination, Paged
from ..domain import vo
from ..domain import entities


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
    def save_project_coordinator(
        self, project_coordinator: vo.ProjectCoordinator
    ) -> vo.ProjectCoordinator | None:
        pass

    @abstractmethod
    def mark_updated(self, project: entities.Project) -> entities.Project:
        pass


class ProjectMemberRepository(ABC):
    @abstractmethod
    def generate_id(self) -> vo.ProjectMembershipId:
        pass

    @abstractmethod
    def save_project_membership(
        self, membership: entities.ProjectMembership
    ) -> entities.ProjectMembership:
        pass


class ProjectCoordinatorRepository(ABC):
    @abstractmethod
    def generate_id(self) -> vo.ProjectCoordinatorId:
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
