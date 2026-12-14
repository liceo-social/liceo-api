from abc import ABC, abstractmethod
from dataclasses import dataclass, field

from .base import BaseResult


@dataclass
class AddMemberToProjectsInput:
    person_id: str
    project_ids: list[str]
    added_by: str


@dataclass
class AddedMemberId:
    id: str
    cycle: str
    type: str


@dataclass(frozen=True)
class AddMemberToProjectsResult(BaseResult):
    members: list[AddedMemberId] = field(default_factory=list)


class AddMemberToProjectsPort(ABC):
    """
    Centralized point to add a person to one or many projects

    For example, when a person is added to the system, the person
    has to be added to at least one project
    """

    @abstractmethod
    def add_member_to_projects(
        self, input: AddMemberToProjectsInput
    ) -> AddMemberToProjectsResult:
        pass


@dataclass
class IsCoordinatorInProjectsInput:
    coordinator_id: str
    project_ids: str


@dataclass(frozen=True)
class IsCoordinatorInProjectsResult(BaseResult):
    is_in_projects: bool = field(default=False)


class IsCoordinatorInProjectsPort:
    @abstractmethod
    def is_coordinator_in_projects(
        self, input: IsCoordinatorInProjectsInput
    ) -> IsCoordinatorInProjectsResult:
        pass
