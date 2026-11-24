from dataclasses import dataclass, field
from enum import Enum
from liceo.infra.domain.vo import Pagination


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
class FindAllCoordinatorsByProjectIdsDTO:
    projects: list[str]


@dataclass
class IsCoordinatorInProjectsDTO:
    coordinator_id: str
    project_ids: list[str]
