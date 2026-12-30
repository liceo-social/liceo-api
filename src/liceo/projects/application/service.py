from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum

from liceo.infra.domain.vo import Paged, Pagination

from ..domain import entities, vo, commands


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
class MemberInput:
    id: str
    type: vo.MemberType


@dataclass
class AddMembersInput:
    project_id: str
    cycle_id: str
    created_by: str
    members: list[MemberInput]

    def get_members(self):
        return [
            vo.ProjectCycleMember(
                id=vo.ProjectCycleMemberId(
                    id=member.id,
                    type=member.type,
                    cycle=vo.ProjectCycleId(self.cycle_id),
                ),
                added_by=vo.UserId(self.created_by),
            )
            for member in self.members
        ]

    def get_member_ids(self):
        return [member.id for member in self.get_members()]

    def get_cycle_id(self) -> vo.ProjectCycleId:
        return vo.ProjectCycleId(self.cycle_id)


@dataclass
class AddPersonToProjectsInput:
    person_id: str
    project_ids: list[str]
    created_by: str


@dataclass
class FindAllProjectCoordinatorsInput:
    project_ids: list[str]

    def get_project_ids_as_vo(self):
        return [vo.ProjectId(id) for id in self.project_ids]


class MemberIdType(Enum):
    PERSON = "PERSON"
    USER = "USER"


@dataclass
class MemberId:
    id: str
    type: MemberIdType


@dataclass
class RemoveMembersFromProjectInput:
    project_id: str
    cycle_id: str
    ids: list[MemberId]
    removed_by: str

    def get_cycle_member_ids(self):
        return [
            vo.ProjectCycleMemberId(
                id=id.id,
                cycle=vo.ProjectCycleId(self.cycle_id),
                type=vo.MemberType(id.type.value),
            )
            for id in self.ids
        ]

    def to_remove_members_command(self):
        cycle_id = vo.ProjectCycleId(self.cycle_id)
        return commands.RemoveMembersCommand(
            removed_by=vo.UserId(self.removed_by),
            cycle_id=cycle_id,
            ids=[
                vo.ProjectCycleMemberId(
                    member.id, cycle_id, vo.MemberType(member.type.value)
                )
                for member in self.ids
            ],
        )


@dataclass
class RemoveCoordinatorsFromProjectInput:
    project_id: str
    coordinator_ids: list[str]
    removed_by: str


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
    def add_members(self, input: AddMembersInput) -> list[vo.ProjectCycleMember]:
        pass

    @abstractmethod
    def add_person_to_projects(
        self, input: AddPersonToProjectsInput
    ) -> list[vo.ProjectCycleMember]:
        pass

    @abstractmethod
    def remove_members(
        self, input: RemoveMembersFromProjectInput
    ) -> list[vo.ProjectCycleMember]:
        pass

    def remove_coordinators_from_project(
        self, input: RemoveCoordinatorsFromProjectInput
    ) -> list[vo.ProjectCoordinator]:
        pass
