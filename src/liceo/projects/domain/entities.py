import datetime
from dataclasses import dataclass, field
from typing import override, Dict, Callable

from liceo.infra.domain.entities import AuditableAggregate
from liceo.infra.domain.error import ValidationError
from liceo.labs.sherlock.domain.entities import AggregateEvent

from ..domain import errors, vo, commands, constants, events


@dataclass(kw_only=True)
class Project(AuditableAggregate[vo.ProjectId, vo.UserId]):
    name: str | None = field(default=None)
    cycles: list[vo.ProjectCycle] = field(default_factory=list)
    description: str | None = field(default=None)
    coordinators: list[vo.ProjectCoordinator] = field(default_factory=list)

    @staticmethod
    def create(cmd: commands.CreateProjectCommand) -> "Project":
        project = Project(cmd.id).append(
            events.ProjectCreated(
                id=cmd.id.id,
                name=cmd.name,
                description=cmd.description,
                created_by=cmd.created_by,
                event_by=vo.UserId(cmd.created_by),
            )
        )

        project = project.add_project_cycle(
            commands.AddProjectCycleCommand(
                id=cmd.initial_cycle_id,
                name=constants.INITIAL_CYCLE_NAME,
                is_active=True,
                active_from=datetime.datetime.now(),
                created_by=vo.UserId(cmd.created_by),
            )
        )

        return project.add_coordinators(
            commands.AddMultipleCoordinatorsCommand(
                user_ids=[cmd.created_by],
                project_id=project.id.id,
                added_by=cmd.created_by,
                is_owner=True,
            )
        )

    def _apply_project_created(self, event: events.ProjectCreated):
        self.mark_created_by(vo.UserId(event.created_by))
        self.id = vo.ProjectId(event.id)
        self.name = event.name
        self.members_count = 0
        self.description = event.description

    def _apply_project_cycle_added(self, event: events.ProjectCycleAdded):
        self.mark_updated_by(vo.UserId(event.created_by))
        # if it's marked as active, deactivate a previous active cycle
        if event.is_active:
            for cycle in self.cycles:
                if cycle.is_active:
                    cycle.is_active = False
        # then append
        self.cycles.append(
            vo.ProjectCycle(
                id=vo.ProjectCycleId(event.id),
                name=event.name,
                is_active=event.is_active,
                active_since=event.active_since,
                active_until=event.active_until,
                project_id=vo.ProjectId(event.project_id),
                created_by=vo.UserId(event.created_by),
            )
        )

    def _apply_project_coordinator_added(self, event: events.ProjectCoordinatorAdded):
        self.mark_updated_by(vo.UserId(event.added_by))
        for user_id in event.user_ids:
            self.coordinators.append(
                vo.ProjectCoordinator(
                    project_id=self.id,
                    user_id=vo.UserId(user_id),
                    created_by=vo.UserId(event.added_by),
                    is_owner=event.is_owner,
                )
            )

    def add_coordinators(self, cmd: commands.AddMultipleCoordinatorsCommand):
        return self.append(
            events.ProjectCoordinatorAdded(
                user_ids=cmd.user_ids,
                project_id=cmd.project_id,
                is_owner=cmd.is_owner,
                added_by=cmd.added_by,
                event_by=vo.UserId(cmd.added_by),
            )
        )

    def add_project_cycle(self, cmd: commands.AddProjectCycleCommand):
        return self.append(
            events.ProjectCycleAdded(
                id=cmd.id.id,
                name=cmd.name,
                is_active=cmd.is_active,
                project_id=self.id.id,
                created_by=cmd.created_by,
                event_by=cmd.created_by,
                active_since=cmd.active_from,
                active_until=cmd.active_until,
            )
        )

    def add_members(self, cmd: commands.AddMultipleMembersCommand):
        if not cmd.cycle_id:
            raise errors.CycleNotFoundError()

        if not self.has_cycle(vo.ProjectCycleId(cmd.cycle_id)):
            raise errors.CycleNotFoundError()

        if not self.is_project_coordinator(vo.ProjectCoordinatorId(cmd.created_by)):
            raise errors.UserIsNotACoordinator()

        return self.append(
            events.MultipleMembersAdded(
                ids=cmd.ids,
                project_id=self.id.id,
                cycle_id=cmd.cycle_id,
                created_by=cmd.created_by,
                event_by=vo.UserId(cmd.created_by),
            )
        )

    def _apply_multiple_members_added(self, event: events.MultipleMembersAdded):
        self.mark_updated_by(vo.UserId(event.created_by))
        for cycle in self.cycles:
            if cycle.id.id == event.cycle_id:
                for id in event.ids:
                    cycle.members.append(
                        vo.ProjectCycleMember(
                            id=vo.ProjectCycleMemberId(id.id, cycle.id, id.type),
                            added_by=vo.UserId(event.created_by),
                        )
                    )

    def remove_members(self, cmd: commands.RemoveMembersCommand):
        if not cmd.removed_by:
            raise ValidationError(field="removed_by")

        if not self.is_project_coordinator(vo.ProjectCoordinatorId(cmd.removed_by.id)):
            raise errors.UserIsNotACoordinator()

        return self.append(
            events.MembersRemoved(
                ids=[id.id for id in cmd.ids],
                project_id=self.id.id,
                cycle_id=cmd.cycle_id.id,
                removed_by=cmd.removed_by.id,
                event_by=cmd.removed_by,
            )
        )

    def _apply_members_removed(self, event: events.MembersRemoved):
        self.mark_updated_by(vo.UserId(event.removed_by))
        for cycle in self.cycles:
            if cycle.id.id == event.cycle_id:
                for member in cycle.members:
                    if member.id.id in event.ids:
                        cycle.members.remove(member)

    def remove_coordinators(self, cmd: commands.RemoveCoordinatorsCommand):
        if not cmd.removed_by:
            raise ValidationError(field="removed_by")

        if not self.is_project_coordinator(vo.ProjectCoordinatorId(cmd.removed_by.id)):
            raise errors.UserIsNotACoordinator()

        if len(self.coordinators) == 1:
            raise errors.CantRemoveTheOnlyRemainingCoordinator()

        return self.append(
            events.CoordinatorsRemoved(
                coordinator_ids=cmd.coordinator_ids,
                removed_by=cmd.removed_by.id,
                project_id=self.id.id,
                event_by=cmd.removed_by,
            )
        )

    def _apply_coordinators_removed(self, event: events.CoordinatorsRemoved):
        self.mark_updated_by(vo.UserId(event.removed_by))
        for coordinator in self.coordinators:
            if coordinator.user_id.id in event.coordinator_ids:
                self.coordinators.remove(coordinator)

    def has_cycle(self, id: vo.ProjectCycleId) -> bool:
        return id in [cycle.id for cycle in self.cycles]

    def is_project_coordinator(self, id: vo.ProjectCoordinatorId) -> bool:
        return id in [
            vo.ProjectCoordinatorId(co.user_id.id) for co in self.coordinators
        ]

    @override
    def get_handlers(self) -> Dict[str, Callable[[AggregateEvent], None]]:
        return {
            constants.PROJECT_CREATED: self._apply_project_created,
            constants.PROJECT_CYCLE_ADDED: self._apply_project_cycle_added,
            constants.MULTIPLE_COORDINATORS_ADDED: self._apply_project_coordinator_added,
            constants.MULTIPLE_MEMBERS_ADDED: self._apply_multiple_members_added,
            constants.MULTIPLE_MEMBERS_REMOVED: self._apply_members_removed,
            constants.MULTIPLE_COORDINATORS_REMOVED: self._apply_coordinators_removed,
        }

    @property
    def active_cycle_id_str(self) -> str | None:
        for cycle in self.cycles:
            if cycle.is_active:
                return cycle.id.id
        return None

    @property
    def owner(self) -> vo.ProjectCoordinator | None:
        for coordinator in self.coordinators:
            if coordinator.is_owner:
                return coordinator
        return None

    @property
    def last_added_cycle(self) -> vo.ProjectCycle | None:
        if not self.cycles:
            return None
        return sorted(self.cycles, key=lambda cycle: cycle.created_at, reverse=False)[0]

    @property
    def active_cycle(self) -> vo.ProjectCycle | None:
        if not self.cycles:
            return None

        for cycle in self.cycles:
            if cycle.is_active:
                return cycle

        return None

    @property
    @override
    def aggregate_type(self) -> str:
        return "PROJECT"
