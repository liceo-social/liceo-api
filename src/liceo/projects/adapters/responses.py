from pydantic import BaseModel

from liceo.infra.domain.vo import Paged

from ..domain.entities import Project
from ..domain.vo import ProjectCoordinator, ProjectMember


class MinimalProjectResponse(BaseModel):
    id: str
    version: int

    @staticmethod
    def from_project(project: Project | None):
        if project:
            return MinimalProjectResponse(id=project.id.id, version=project._version)


class ProjectResponse(BaseModel):
    id: str
    version: int
    name: str
    description: str

    @staticmethod
    def from_project(project: Project):
        return ProjectResponse(
            id=project.id.id,
            version=project._version,
            name=project.name,
            description=project.description,
        )


class ListProjectsResponse(BaseModel):
    data: list[ProjectResponse]
    total: int

    @staticmethod
    def from_paged(paged: Paged[Project]) -> "ListProjectsResponse":
        return ListProjectsResponse(
            data=paged.map(ProjectResponse.from_project).data, total=paged.total
        )


class ProjectMembershipResponse(BaseModel):
    person: str
    project: str

    @staticmethod
    def from_project_membership(membership: ProjectMember | None):
        if membership:
            return ProjectMembershipResponse(
                person=membership.person_id.id,
                project=membership.project_id.id,
            )


class ProjectCoordinatorResponse(BaseModel):
    user: str
    project: str
    is_owner: bool

    @staticmethod
    def from_coordinator(coordinator: ProjectCoordinator | None):
        if coordinator:
            return ProjectCoordinatorResponse(
                user=coordinator.user_id.id,
                project=coordinator.project_id.id,
                is_owner=coordinator.is_owner,
            )


class ListProjectsCoordinatorsResponse(BaseModel):
    data: list[ProjectCoordinatorResponse]
    total: int

    @staticmethod
    def from_paged(paged: Paged[ProjectCoordinator]):
        coordinators = map(ProjectCoordinatorResponse.from_coordinator, paged.data)
        return ListProjectsCoordinatorsResponse(
            data=[c for c in coordinators if c], total=paged.total
        )
