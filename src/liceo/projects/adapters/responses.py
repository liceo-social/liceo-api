from pydantic import BaseModel

from liceo.infra.domain.vo import Paged

from ..domain.entities import Project
from ..domain.vo import ProjectCoordinator, ProjectCycleMember, ProjectCycleId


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


class ProjectMemberResponse(BaseModel):
    person: str
    project: str


class ListProjectMembersResponse(BaseModel):
    data: list[ProjectMemberResponse]
    total: int

    @staticmethod
    def from_list(members: list[ProjectCycleMember]):
        return ListProjectMembersResponse(
            data=[
                ProjectMemberResponse(
                    person=member.person_id.id, project=member.project_id.id
                )
                for member in members
            ],
            total=len(members),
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

    @staticmethod
    def from_list(coordinators: list[ProjectCoordinator]):
        result = []
        for coordinator in coordinators:
            next = ProjectCoordinatorResponse.from_coordinator(coordinator)
            if next:
                result.append(next)
        return ListProjectsCoordinatorsResponse(data=result, total=len(result))


class AddCycleResponse(BaseModel):
    id: str

    @staticmethod
    def from_vo(id: ProjectCycleId) -> "AddCycleResponse":
        return AddCycleResponse(id=id.id)


class RemoveMembersResponse(BaseModel):
    data: list[ProjectMemberResponse]
    total: int

    @staticmethod
    def from_list(members: list[ProjectCycleMember]):
        return ListProjectMembersResponse(
            data=[
                ProjectMemberResponse(
                    person=member.person_id.id, project=member.project_id.id
                )
                for member in members
            ],
            total=len(members),
        )


class RemoveCoordinatorsResponse(BaseModel):
    data: list[ProjectCoordinatorResponse]
    total: int

    @staticmethod
    def from_list(members: list[ProjectCoordinator]):
        return ListProjectMembersResponse(
            data=[
                ProjectCoordinatorResponse(
                    project=member.project_id,
                    user=member.user_id,
                    is_owner=member.is_owner,
                )
                for member in members
            ],
            total=len(members),
        )
