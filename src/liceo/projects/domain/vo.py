import datetime
from enum import Enum
from dataclasses import dataclass, field

from liceo.labs.sherlock.domain.entities import AggregateId


@dataclass
class UserId(AggregateId):
    id: str


@dataclass
class ProjectId(AggregateId):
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
class ProjectId(AggregateId):
    id: str


@dataclass
class ProjectCycleId(AggregateId):
    id: str


class MemberType(Enum):
    PERSON = "PERSON"
    USER = "USER"


@dataclass
class ProjectCycleMemberId:
    id: str
    cycle: ProjectCycleId
    type: MemberType


@dataclass
class ProjectCycleMember:
    id: ProjectCycleMemberId
    added_by: UserId


@dataclass
class ProjectCycle:
    id: ProjectCycleId
    # only one cycle per project can be active at the same time
    is_active: bool
    project_id: ProjectId
    # from which date the cycle has been active
    active_since: datetime
    # at which date the cycle is considered no longer active
    active_until: datetime
    created_by: UserId
    # when the project has been created
    created_at: datetime = field(default=datetime.datetime.now())
    # name of the cycle
    name: str | None = field(default=None)
    # members of this cycle
    members: list[ProjectCycleMember] = field(default_factory=list)
