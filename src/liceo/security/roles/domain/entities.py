from typing import Callable, Dict, Set, override
from dataclasses import dataclass
from liceo.labs.sherlock.domain.entities import AggregateEvent
from liceo.labs.sherlock.domain.errors import ConcurrentException
from liceo.infra.domain.entities import AuditableAggregate
from liceo.security.roles.domain import vo, commands, events, errors, constants


class Role(AuditableAggregate[vo.RoleId, vo.UserId]):
    name: str
    description: str
    permissions: Set[vo.PermissionId] = set()

    @staticmethod
    def create(cmd: commands.CreateRoleCommand):
        if not cmd.is_admin:
            raise errors.AttemptedByNoAdmin()

        return Role(id=cmd.next_id()).append(
            events.RoleCreated(
                event_by=cmd.created_by,
                created_by=cmd.created_by,
                name=cmd.name,
                description=cmd.description,
                permissions=cmd.permissions,
            )
        )

    def _apply_role_created(self, event: events.RoleCreated):
        self.mark_created_by(event.created_by)
        self.name = event.name
        self.description = event.description
        self.permissions = event.permissions

    def modify_details(self, cmd: commands.ChangeRoleDetailsCommand):
        if not self.check_version_matches(cmd.expected_version):
            raise ConcurrentException()

        if not cmd.is_admin:
            raise errors.AttemptedByNoAdmin()

        return self.append(
            events.RoleDetailsChanged(
                event_by=cmd.updated_by,
                updated_by=cmd.updated_by,
                name=cmd.name,
                description=cmd.description,
            )
        )

    def _apply_role_details_changed(self, event: events.RoleDetailsChanged):
        self.mark_updated_by(event.updated_by)
        self.name = event.name
        self.description = event.description


    def modify_permissions(self, cmd: commands.ModifyPermissionsCommand):
        if not self.check_version_matches(cmd.expected_version):
            raise ConcurrentException()

        if not cmd.is_admin:
            raise errors.AttemptedByNoAdmin()

        return self.append(
            events.PermissionsModified(
                changed_by=cmd.changed_by,
                event_by=cmd.changed_by,
                permissions=cmd.permissions,
            )
        )

    def _apply_permissions_modified(self, event: events.PermissionsModified):
        self.mark_updated_by(event.changed_by)
        self.permissions = set()
        for permission in event.permissions:
            self.permissions.add(permission)

        self.mark_updated_by(event.changed_by)

    def delete(self, cmd: commands.DeleteRoleCommand):
        if not self.check_version_matches(cmd.expected_version):
            raise ConcurrentException()

        if not cmd.is_admin:
            raise errors.AttemptedByNoAdmin()

        return self.append(
            events.RoleDeleted(event_by=cmd.deleted_by, deleted_by=cmd.deleted_by)
        )

    def _apply_role_deleted(self, event: events.RoleDeleted):
        self.mark_deleted_by(event.deleted_by)
        self.permissions = set()

    @override
    def get_handlers(self) -> Dict[str, Callable[[AggregateEvent], None]]:
        return {
            constants.ROLE_CREATED: self._apply_role_created,
            constants.ROLE_DETAILS_CHANGED: self._apply_role_details_changed,
            constants.ROLE_PERMISSIONS_CHANGED: self._apply_permissions_modified,
            constants.ROLE_DELETED: self._apply_role_deleted
        }

    @property
    def aggregate_type(self) -> str:
        return "ROLE"
