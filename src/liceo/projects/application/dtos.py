from dataclasses import dataclass, field
from enum import Enum
from liceo.infra.domain.vo import Pagination


@dataclass
class CreateProjectDTO:
    name: str
    description: str
    created_by: str


@dataclass
class FilterProjectsDTO:
    name: str | None = field(default=None)
    pagination: Pagination | None = field(default_factory=Pagination)


class MemberIdType(Enum):
    PERSON = "PERSON"
    USER = "USER"


@dataclass
class MemberId:
    id: str
    type: MemberIdType


@dataclass
class AddMembersDTO:
    project_id: str
    cycle_id: str
    ids: list[MemberId]
    created_by: str


@dataclass
class AddPersonToProjectsDTO:
    person_id: str
    project_ids: list[str]
    created_by: str


@dataclass
class RemoveMembersFromProjectDTO:
    project_id: str
    cycle_id: str
    ids: list[MemberId]
    removed_by: str


@dataclass
class RemoveCoordinatorsFromProjectDTO:
    project_id: str
    coordinator_ids: list[str]
    removed_by: str


@dataclass
class AddMultipleCoordinatorsDTO:
    user_ids: list[str]
    project_id: str
    is_owner: bool
    added_by: str


@dataclass
class FindAllCoordinatorsByProjectIdsDTO:
    projects: list[str]


@dataclass
class IsCoordinatorInProjectsDTO:
    coordinator_id: str
    project_ids: list[str]


@dataclass
class AddProjectCycleDTO:
    project_id: str
    added_by: str
    name: str | None
    is_active: bool = field(default=False)
