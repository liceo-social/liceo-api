from dataclasses import dataclass
from datetime import datetime

from liceo.labs.sherlock.domain.entities import AggregateEvent

from ..domain import vo, constants


@dataclass(kw_only=True)
class ProjectCreated(AggregateEvent):
    event_type: str = constants.PROJECT_CREATED
    id: str
    name: str
    description: str
    created_by: str


@dataclass(kw_only=True)
class ProjectCoordinatorAdded(AggregateEvent):
    event_type: str = constants.MULTIPLE_COORDINATORS_ADDED
    user_ids: list[str]
    project_id: str
    is_owner: bool
    added_by: str


@dataclass(kw_only=True)
class MultipleMembersAdded(AggregateEvent):
    event_type: str = constants.MULTIPLE_MEMBERS_ADDED
    ids: list[vo.ProjectCycleMemberId]
    project_id: str
    cycle_id: str
    created_by: str


@dataclass(kw_only=True)
class MembersRemoved(AggregateEvent):
    event_type: str = constants.MULTIPLE_MEMBERS_REMOVED
    ids: list[vo.ProjectCycleMemberId]
    cycle_id: str
    project_id: str
    removed_by: str


@dataclass(kw_only=True)
class CoordinatorsRemoved(AggregateEvent):
    event_type: str = constants.MULTIPLE_COORDINATORS_REMOVED
    project_id: str
    coordinator_ids: list[str]
    removed_by: str


@dataclass(kw_only=True)
class ProjectCycleAdded(AggregateEvent):
    event_type: str = constants.PROJECT_CYCLE_ADDED
    id: str
    project_id: str
    active_since: datetime
    active_until: datetime
    created_by: str
    name: str | None = None
    is_active: bool = False
