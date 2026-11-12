from dataclasses import dataclass

from liceo.labs.sherlock.domain.entities import AggregateId


@dataclass
class UserId(AggregateId):
    id: str


@dataclass
class ProjectId(AggregateId):
    id: str


@dataclass
class ProjectMembershipId(AggregateId):
    id: str


@dataclass
class ProjectCoordinatorId(AggregateId):
    id: str


@dataclass
class ProjectCoordinator:
    user_id: UserId
    project_id: ProjectId
    created_by: UserId
    is_owner: bool


@dataclass
class PersonId(AggregateId):
    id: str


@dataclass
class ProjectMember:
    person_id: PersonId
    project_id: ProjectId
    added_by: UserId
