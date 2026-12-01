from pydantic import BaseModel, Field

from liceo.infra.domain.vo import Pagination
from liceo.security.common.adapters.requests import UserContextModel

from ..application import service
from ..domain import vo


class CreateProjectDetails(BaseModel):
    name: str
    description: str


class CreateProjectRequest(BaseModel):
    details: CreateProjectDetails
    created_by: UserContextModel

    def to_input(self) -> service.CreateProjectInput:
        return service.CreateProjectInput(
            name=self.details.name,
            description=self.details.description,
            created_by=self.created_by.id,
        )


class ListProjectsRequest(BaseModel):
    name: str | None = Field(default=None)
    max: int = Field(default=10, lt=20)
    page: int = Field(default=1)

    def to_input(self) -> service.FilterProjectsInput:
        return service.FilterProjectsInput(
            name=self.name, pagination=Pagination(max=self.max, page=self.page)
        )


class MemberIdItem(BaseModel):
    id: str
    type: str


class AddMembersToProjectBody(BaseModel):
    ids: list[MemberIdItem]


class AddMembersToProjectRequest(BaseModel):
    created_by: UserContextModel
    project_id: str
    cycle_id: str
    members: AddMembersToProjectBody

    def to_input(self) -> service.AddMembersInput:
        return service.AddMembersInput(
            project_id=self.project_id,
            cycle_id=self.cycle_id,
            members=[
                service.MemberInput(id=member.id, type=vo.MemberType(member.type))
                for member in self.members.ids
            ],
            created_by=self.created_by.id,
        )


class AddCoordinatorPayload(BaseModel):
    user_ids: list[str]


class AddCoordinatorsToProjectRequest(BaseModel):
    added_by: UserContextModel
    is_owner: bool = Field(default=False)
    payload: AddCoordinatorPayload
    project_id: str

    def to_input(self) -> service.AddMultipleCoordinatorsInput:
        return service.AddMultipleCoordinatorsInput(
            user_ids=self.payload.user_ids,
            project_id=self.project_id,
            added_by=self.added_by.id,
            is_owner=self.is_owner,
        )


class FindAllCoordinatorsByProjectsRequest(BaseModel):
    projects: list[str]

    def to_input(self) -> service.FindAllProjectCoordinatorsInput:
        return service.FindAllProjectCoordinatorsInput(projects=self.projects)


class AddCycleRequest(BaseModel):
    name: str | None
    project_id: str
    added_by: str
    is_active: bool = False

    def to_input(self) -> service.AddProjectCycleInput:
        return service.AddProjectCycleInput(
            name=self.name,
            project_id=self.project_id,
            added_by=self.added_by,
            is_active=self.is_active,
        )


class RemoveMembersPayload(BaseModel):
    ids: list[MemberIdItem]


class RemoveMembersRequest(BaseModel):
    ids: list[MemberIdItem]
    cycle_id: str
    project_id: str
    removed_by: str

    def to_input(self):
        return service.RemoveMembersFromProjectInput(
            project_id=self.project_id,
            cycle_id=self.cycle_id,
            ids=[
                service.MemberId(id.id, service.MemberIdType(id.type))
                for id in self.ids
            ],
            removed_by=self.removed_by,
        )


class RemoveCoordinatorsPayload(BaseModel):
    coordinator_ids: list[str]


class RemoveCoordinatorsRequest(BaseModel):
    project_id: str
    coordinator_ids: list[str]
    removed_by: str

    def to_input(self):
        return service.RemoveCoordinatorsFromProjectInput(
            project_id=self.project_id,
            coordinator_ids=self.coordinator_ids,
            removed_by=self.removed_by,
        )
