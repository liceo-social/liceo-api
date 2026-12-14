import datetime
from dataclasses import dataclass, field
from typing import override

from liceo.infra.domain.entities import AuditableAggregate
from liceo.infra.domain.error import ValidationError
from liceo.labs.sherlock.domain.entities import AggregateEvent

from ..domain import errors, vo

INITIAL_CYCLE_NAME = "initial"


@dataclass(kw_only=True)
class Project(AuditableAggregate[vo.ProjectId, vo.UserId]):
    @dataclass
    class CreateProjectCommand:
        id: vo.ProjectId
        initial_cycle_id: vo.ProjectCycleId
        name: str
        description: str
        created_by: str

    @dataclass(kw_only=True)
    class ProjectCreated(AggregateEvent):
        event_type: str = "PROJECT_CREATED"
        id: str
        name: str
        description: str
        created_by: str

        def handle(self, aggregate: "Project"):
            aggregate.mark_created_by(vo.UserId(self.created_by))
            aggregate.id = vo.ProjectId(self.id)
            aggregate.name = self.name
            aggregate.members_count = 0
            aggregate.description = self.description

    @dataclass
    class AddMultipleCoordinatorsCommand:
        user_ids: list[str]
        project_id: str
        is_owner: bool
        added_by: str

    @dataclass(kw_only=True)
    class ProjectCoordinatorAdded(AggregateEvent):
        event_type: str = "MULTIPLE_COORDINATORS_ADDED"
        user_ids: list[str]
        project_id: str
        is_owner: bool
        added_by: str

        def handle(self, aggregate: "Project"):
            aggregate.mark_updated_by(vo.UserId(self.added_by))
            for user_id in self.user_ids:
                aggregate.coordinators.append(
                    vo.ProjectCoordinator(
                        project_id=aggregate.id,
                        user_id=vo.UserId(user_id),
                        created_by=vo.UserId(self.added_by),
                        is_owner=self.is_owner,
                    )
                )

    @dataclass
    class AddMultipleMembersCommand:
        ids: list[vo.ProjectCycleMemberId]
        cycle_id: str
        created_by: str

    @dataclass(kw_only=True)
    class MultipleMembersAdded(AggregateEvent):
        event_type: str = "MULTIPLE_MEMBERS_ADDED"
        ids: list[vo.ProjectCycleMemberId]
        project_id: str
        cycle_id: str
        created_by: str

        def handle(self, aggregate: "Project"):
            aggregate.mark_updated_by(vo.UserId(self.created_by))
            for cycle in aggregate.cycles:
                if cycle.id.id == self.cycle_id:
                    for id in self.ids:
                        cycle.members.append(
                            vo.ProjectCycleMember(
                                id=vo.ProjectCycleMemberId(id.id, cycle.id, id.type),
                                added_by=vo.UserId(self.created_by),
                            )
                        )

    @dataclass
    class RemoveMembersCommand:
        removed_by: vo.UserId
        cycle_id: vo.ProjectCycleId
        ids: list[vo.ProjectCycleMemberId]

    @dataclass(kw_only=True)
    class MembersRemoved(AggregateEvent):
        event_type: str = "MULTIPLE_MEMBERS_REMOVED"
        ids: list[vo.ProjectCycleMemberId]
        cycle_id: str
        project_id: str
        removed_by: str

        def handle(self, aggregate: "Project"):
            aggregate.mark_updated_by(vo.UserId(self.removed_by))
            for cycle in aggregate.cycles:
                if cycle.id.id == self.cycle_id:
                    for member in cycle.members:
                        if member.id.id in self.ids:
                            cycle.members.remove(member)

    @dataclass
    class RemoveCoordinatorsCommand:
        removed_by: vo.UserId
        coordinator_ids: list[str]

    @dataclass(kw_only=True)
    class CoordinatorsRemoved(AggregateEvent):
        event_type: str = "MULTIPLE_COORDINATORS_REMOVED"
        project_id: str
        coordinator_ids: list[str]
        removed_by: str

        def handle(self, aggregate: "Project"):
            aggregate.mark_updated_by(vo.UserId(self.removed_by))
            for coordinator in aggregate.coordinators:
                if coordinator.user_id.id in self.coordinator_ids:
                    aggregate.coordinators.remove(coordinator)

    @dataclass
    class AddProjectCycleCommand:
        id: vo.ProjectCycleId
        created_by: vo.UserId
        name: str | None = None
        is_active: bool = False
        active_from: datetime.datetime | None = None
        active_until: datetime.datetime | None = None

    @dataclass(kw_only=True)
    class ProjectCycleAdded(AggregateEvent):
        event_type: str = "PROJECT_CYCLE_ADDED"
        id: str
        project_id: str
        active_since: datetime
        active_until: datetime
        created_by: str
        name: str | None = None
        is_active: bool = False

        def handle(self, aggregate: "Project"):
            aggregate.mark_updated_by(vo.UserId(self.created_by))
            # if it's marked as active, deactivate a previous active cycle
            if self.is_active:
                for cycle in aggregate.cycles:
                    if cycle.is_active:
                        cycle.is_active = False
            # then append
            aggregate.cycles.append(
                vo.ProjectCycle(
                    id=vo.ProjectCycleId(self.id),
                    name=self.name,
                    is_active=self.is_active,
                    active_since=self.active_since,
                    active_until=self.active_until,
                    project_id=vo.ProjectId(self.project_id),
                    created_by=vo.UserId(self.created_by),
                )
            )

    name: str | None = field(default=None)
    cycles: list[vo.ProjectCycle] = field(default_factory=list)
    description: str | None = field(default=None)
    coordinators: list[vo.ProjectCoordinator] = field(default_factory=list)

    @staticmethod
    def create(cmd: CreateProjectCommand) -> "Project":
        project = Project(cmd.id).append(
            Project.ProjectCreated(
                id=cmd.id.id,
                name=cmd.name,
                description=cmd.description,
                created_by=cmd.created_by,
                event_by=vo.UserId(cmd.created_by),
            )
        )

        project = project.add_project_cycle(
            Project.AddProjectCycleCommand(
                id=cmd.initial_cycle_id,
                name=INITIAL_CYCLE_NAME,
                is_active=True,
                active_from=datetime.datetime.now(),
                created_by=vo.UserId(cmd.created_by),
            )
        )

        return project.add_coordinators(
            Project.AddMultipleCoordinatorsCommand(
                user_ids=[cmd.created_by],
                project_id=project.id.id,
                added_by=cmd.created_by,
                is_owner=True,
            )
        )

    def add_coordinators(self, cmd: AddMultipleCoordinatorsCommand):
        return self.append(
            Project.ProjectCoordinatorAdded(
                user_ids=cmd.user_ids,
                project_id=cmd.project_id,
                is_owner=cmd.is_owner,
                added_by=cmd.added_by,
                event_by=vo.UserId(cmd.added_by),
            )
        )

    def add_project_cycle(self, cmd: AddProjectCycleCommand):
        return self.append(
            Project.ProjectCycleAdded(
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

    def add_members(self, cmd: AddMultipleMembersCommand):
        if not cmd.cycle_id:
            raise errors.CycleNotFoundError()

        if not self.has_cycle(vo.ProjectCycleId(cmd.cycle_id)):
            raise errors.CycleNotFoundError()

        if not self.is_project_coordinator(vo.ProjectCoordinatorId(cmd.created_by)):
            raise errors.UserIsNotACoordinator()

        return self.append(
            Project.MultipleMembersAdded(
                ids=cmd.ids,
                project_id=self.id.id,
                cycle_id=cmd.cycle_id,
                created_by=cmd.created_by,
                event_by=vo.UserId(cmd.created_by),
            )
        )

    def remove_members(self, cmd: RemoveMembersCommand):
        if not cmd.removed_by:
            raise ValidationError(field="removed_by")

        if not self.is_project_coordinator(vo.ProjectCoordinatorId(cmd.removed_by.id)):
            raise errors.UserIsNotACoordinator()

        return self.append(
            self.MembersRemoved(
                ids=[id.id for id in cmd.ids],
                project_id=self.id.id,
                cycle_id=cmd.cycle_id.id,
                removed_by=cmd.removed_by.id,
                event_by=cmd.removed_by,
            )
        )

    def remove_coordinators(self, cmd: RemoveCoordinatorsCommand):
        if not cmd.removed_by:
            raise ValidationError(field="removed_by")

        if not self.is_project_coordinator(vo.ProjectCoordinatorId(cmd.removed_by.id)):
            raise errors.UserIsNotACoordinator()

        if len(self.coordinators) == 1:
            raise errors.CantRemoveTheOnlyRemainingCoordinator()

        return self.append(
            self.CoordinatorsRemoved(
                coordinator_ids=cmd.coordinator_ids,
                removed_by=cmd.removed_by.id,
                project_id=self.id.id,
                event_by=cmd.removed_by,
            )
        )

    def has_cycle(self, id: vo.ProjectCycleId) -> bool:
        return id in [cycle.id for cycle in self.cycles]

    def is_project_coordinator(self, id: vo.ProjectCoordinatorId) -> bool:
        return id in [
            vo.ProjectCoordinatorId(co.user_id.id) for co in self.coordinators
        ]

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
