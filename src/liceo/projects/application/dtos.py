from dataclasses import dataclass

from liceo.infra.domain.vo import Pagination


@dataclass
class CreateProjectDTO:
    name: str
    description: str
    created_by: str


@dataclass
class FilterProjectsDTO:
    name: str | None
    pagination: Pagination


@dataclass
class AddMultipleMembersDTO:
    project_id: str
    people_ids: list[str]
    created_by: str


@dataclass
class AddMemberToProjectsDTO:
    person_id: str
    project_ids: list[str]
    created_by: str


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
