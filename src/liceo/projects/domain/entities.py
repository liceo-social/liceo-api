from dataclasses import dataclass, field
from typing import override

from liceo.infra.domain.entities import AuditableAggregate
from liceo.infra.domain.error import ValidationError
from liceo.labs.sherlock.domain.entities import AggregateEvent

from ..domain import errors, vo


@dataclass(kw_only=True)
class Project(AuditableAggregate[vo.ProjectId, vo.UserId]):
    @dataclass
    class CreateProjectCommand:
        id: vo.ProjectId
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
        project_id: str
        people_ids: list[str]
        created_by: str

    @dataclass(kw_only=True)
    class MultipleMembersAdded(AggregateEvent):
        event_type: str = "MULTIPLE_MEMBERS_ADDED"
        people_ids: list[str]
        project_id: str
        created_by: str

        def handle(self, aggregate: "Project"):
            aggregate.mark_updated_by(vo.UserId(self.created_by))
            for id in self.people_ids:
                aggregate.members.append(
                    vo.ProjectMember(
                        person_id=vo.PersonId(id),
                        project_id=vo.ProjectId(self.project_id),
                        added_by=vo.UserId(self.created_by),
                    )
                )

    @dataclass
    class RemoveMembersCommand:
        removed_by: vo.UserId
        member_ids: list[vo.PersonId]

    @dataclass(kw_only=True)
    class MembersRemoved(AggregateEvent):
        event_type: str = "MULTIPLE_MEMBERS_REMOVED"
        people_ids: list[str]
        project_id: str
        removed_by: str

        def handle(self, aggregate: "Project"):
            aggregate.mark_updated_by(vo.UserId(self.removed_by))
            for member in aggregate.members:
                if member.person_id.id in self.people_ids:
                    aggregate.members.remove(member)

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

    name: str | None = field(default=None)
    description: str | None = field(default=None)
    coordinators: list[vo.ProjectCoordinator] = field(default_factory=list)
    members: list[vo.ProjectMember] = field(default_factory=list)
    members_count: int = field(default=0)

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

    def add_members(self, cmd: AddMultipleMembersCommand):
        return self.append(
            Project.MultipleMembersAdded(
                people_ids=cmd.people_ids,
                project_id=cmd.project_id,
                created_by=cmd.created_by,
                event_by=vo.UserId(cmd.created_by),
            )
        )

    def remove_members(self, cmd: RemoveMembersCommand):
        if not cmd.removed_by:
            raise ValidationError(field="removed_by")

        return self.append(
            self.MembersRemoved(
                people_ids=[id.id for id in cmd.member_ids],
                project_id=self.id.id,
                removed_by=cmd.removed_by.id,
                event_by=cmd.removed_by,
            )
        )

    def remove_coordinators(self, cmd: RemoveCoordinatorsCommand):
        if not cmd.removed_by:
            raise ValidationError(field="removed_by")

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

    @property
    def owner(self) -> vo.ProjectCoordinator | None:
        for coordinator in self.coordinators:
            if coordinator.is_owner:
                return coordinator
        return None

    @property
    @override
    def aggregate_type(self) -> str:
        return "PROJECT"
