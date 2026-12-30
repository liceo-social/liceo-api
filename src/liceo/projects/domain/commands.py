import datetime
from dataclasses import dataclass
from . import vo


@dataclass
class CreateProjectCommand:
    id: vo.ProjectId
    initial_cycle_id: vo.ProjectCycleId
    name: str
    description: str
    created_by: str


@dataclass
class AddMultipleCoordinatorsCommand:
    user_ids: list[str]
    project_id: str
    is_owner: bool
    added_by: str


@dataclass
class AddMultipleMembersCommand:
    ids: list[vo.ProjectCycleMemberId]
    cycle_id: str
    created_by: str


@dataclass
class RemoveMembersCommand:
    removed_by: vo.UserId
    cycle_id: vo.ProjectCycleId
    ids: list[vo.ProjectCycleMemberId]


@dataclass
class RemoveCoordinatorsCommand:
    removed_by: vo.UserId
    coordinator_ids: list[str]


@dataclass
class AddProjectCycleCommand:
    id: vo.ProjectCycleId
    created_by: vo.UserId
    name: str | None = None
    is_active: bool = False
    active_from: datetime.datetime | None = None
    active_until: datetime.datetime | None = None
