from dataclasses import dataclass
from typing import override
from liceo.infra.domain.entities import AuditableAggregate
from liceo.labs.sherlock.domain.entities import AggregateEvent
from ..domain import vo, errors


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
        id: vo.ProjectId
        name: str
        description: str
        created_by: str

        def handle(self, aggregate: "Project"):
            aggregate.mark_created_by(vo.UserId(self.created_by))
            aggregate.id = self.id
            aggregate.name = self.name
            aggregate.members_count = 0
            aggregate.description = self.description

    @dataclass
    class AddProjectCoordinatorCommand:
        id: vo.ProjectCoordinatorId
        user_id: str
        project_id: str
        is_owner: bool
        added_by: str

    @dataclass(kw_only=True)
    class ProjectCoordinatorAdded(AggregateEvent):
        event_type: str = "COORDINATOR_ADDED"
        user_id: str
        project_id: str
        is_owner: bool
        added_by: str

        def handle(self, aggregate: "ProjectCoordinator"):
            aggregate.mark_updated_by(vo.UserId(self.added_by))
            aggregate.coordinators.append(
                vo.ProjectCoordinator(
                    project_id=aggregate.id,
                    user_id=vo.UserId(self.user_id),
                    created_by=vo.UserId(self.added_by),
                    is_owner=self.is_owner
                )
            )

    name: str
    description: str
    coordinators: list[vo.ProjectCoordinator] = []
    members_count: int

    @staticmethod
    def create(cmd: CreateProjectCommand) -> "Project":
        project = Project(cmd.id).append(
            Project.ProjectCreated(
                id=cmd.id,
                name=cmd.name,
                description=cmd.description,
                created_by=cmd.created_by,
                event_by=vo.UserId(cmd.created_by)
            )
        )
        
        return project.add_coordinator(
            Project.AddProjectCoordinatorCommand(
                id=vo.ProjectCoordinatorId(id=cmd.created_by),
                user_id=cmd.created_by,
                project_id=project.id.id,
                added_by=vo.UserId(cmd.created_by),
                is_owner=True
            )
        )

    def add_coordinator(self, cmd: AddProjectCoordinatorCommand):
        return self.append(
            Project.ProjectCoordinatorAdded(
                user_id=cmd.user_id,
                project_id=cmd.project_id,
                is_owner=cmd.is_owner,
                added_by=cmd.added_by,
                event_by=vo.UserId(cmd.added_by)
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


class ProjectMembership(AuditableAggregate[vo.ProjectMembershipId, vo.UserId]):
    @dataclass
    class CreateMembershipCommand:
        id: vo.ProjectMembershipId
        person_id: str
        project_id: str
        created_by: str

    @dataclass(kw_only=True)
    class MembershipCreated(AggregateEvent):
        event_type: str = "MEMBERSHIP_ADDED"
        person_id: str
        project_id: str
        created_by: str

        def handle(self, aggregate: "ProjectMembership"):
            aggregate.mark_created_by(vo.UserId(self.created_by))
            aggregate.person = vo.PersonId(self.person_id)
            aggregate.project = vo.ProjectId(self.project_id)

    person: vo.PersonId
    project: vo.ProjectId

    @property
    @override
    def aggregate_type(self) -> str:
        return "PROJECT_MEMBERSHIP"

    @staticmethod
    def create(cmd: CreateMembershipCommand):
        return ProjectMembership(cmd.id).append(
            ProjectMembership.MembershipCreated(
                person_id=cmd.person_id,
                project_id=cmd.project_id,
                created_by=cmd.created_by,
                event_by=vo.UserId(cmd.created_by)
            )
        )