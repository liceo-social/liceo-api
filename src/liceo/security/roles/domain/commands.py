from typing import Callable, Set
from dataclasses import dataclass
from liceo.infra.domain.entities import VersionAwareCommand
from liceo.security.roles.domain import vo

@dataclass
class CreateRoleCommand:
    next_id: Callable[[], vo.RoleId]
    is_admin: bool
    name: str
    description: str
    permissions: Set[vo.PermissionId]
    created_by: vo.UserId

@dataclass
class ChangeRoleDetailsCommand(VersionAwareCommand):
    name: str
    description: str
    is_admin: bool
    updated_by: vo.UserId


@dataclass
class ModifyPermissionsCommand(VersionAwareCommand):
    permissions: Set[vo.PermissionId]
    is_admin: bool
    changed_by: vo.UserId

@dataclass
class DeleteRoleCommand(VersionAwareCommand):
    is_admin: bool
    deleted_by: vo.UserId