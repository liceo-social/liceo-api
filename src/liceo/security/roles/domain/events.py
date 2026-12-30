from typing import Set
from dataclasses import dataclass
from liceo.labs.sherlock.domain.entities import AggregateEvent
from liceo.security.roles.domain import vo, constants

@dataclass(kw_only=True)
class RoleCreated(AggregateEvent):
    event_type: str = constants.ROLE_CREATED
    name: str
    description: str
    permissions: Set[vo.PermissionId]
    created_by: vo.UserId



@dataclass(kw_only=True)
class RoleDetailsChanged(AggregateEvent):
    event_type: str = constants.ROLE_DETAILS_CHANGED
    name: str
    description: str
    updated_by: vo.UserId


@dataclass(kw_only=True)
class PermissionsModified(AggregateEvent):
    event_type: str = constants.ROLE_PERMISSIONS_CHANGED
    permissions: Set[vo.PermissionId]
    changed_by: vo.UserId



@dataclass(kw_only=True)
class RoleDeleted(AggregateEvent):
    event_type: str = constants.ROLE_DELETED
    deleted_by: vo.UserId