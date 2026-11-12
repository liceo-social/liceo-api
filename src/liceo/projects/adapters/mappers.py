from liceo.infra.domain.entities import AuditInfo

from ..application import dtos
from ..domain import entities, vo


def from_row_to_project(row: dict) -> entities.Project | None:
    print(row)
    if not row:
        return
    project = entities.Project(vo.ProjectId(row["id"]))
    project._version = row["version"]
    project.name = row["name"]
    project.description = row["description"]
    project.audit = AuditInfo(created_by=vo.UserId(row["created_by"]))
    project.audit.created_at = row["created_at"]
    return project


def from_row_to_project_coordinator(row: dict) -> vo.ProjectCoordinator:
    coordinator = entities.ProjectCoordinator(vo.ProjectCoordinatorId(row["id"]))
    coordinator._version = row["version"]
    coordinator.project = vo.ProjectId(row["project_id"])
    coordinator.user = vo.UserId(row["user_id"])
    coordinator.is_owner = row["is_owner"]
    coordinator.audit = AuditInfo(created_by=vo.UserId(row["created_by"]))
    coordinator.audit.created_at = row["created_at"]
    return coordinator


def from_create_dto_to_create_command(id: vo.ProjectId, dto: dtos.CreateProjectDTO):
    return entities.Project.CreateProjectCommand(
        id=id,
        name=dto.name,
        description=dto.description,
        created_by=dto.created_by,
    )


def from_coordinator_to_dto(vo: vo.ProjectCoordinator):
    return dtos.AddCoordinatorToProjectDTO(
        is_owner=vo.is_owner,
        user_id=vo.user_id.id,
        project_id=vo.project_id,
        added_by=vo.created_by,
    )


def from_add_coordinator_dto_to_vo(
    dto: dtos.AddCoordinatorToProjectDTO,
) -> vo.ProjectCoordinator:
    return vo.ProjectCoordinator(
        user_id=vo.UserId(dto.user_id),
        project_id=vo.ProjectId(dto.project_id),
        created_by=vo.UserId(dto.added_by),
        is_owner=dto.is_owner,
    )


def from_add_coordinator_dto_to_command(
    dto: dtos.AddCoordinatorToProjectDTO,
) -> entities.Project.AddProjectCoordinatorCommand:
    return entities.Project.AddProjectCoordinatorCommand(
        user_id=dto.user_id,
        project_id=dto.project_id,
        is_owner=dto.is_owner,
        added_by=dto.added_by,
    )


def from_add_member_dto_to_cmd(
    dto: dtos.AddMemberToProjectDTO,
) -> entities.Project.CreateMembershipCommand:
    return entities.Project.CreateMembershipCommand(
        project_id=dto.project_id,
        person_id=dto.person_id,
        created_by=dto.created_by,
    )


def from_add_member_dto_to_vo(dto: dtos.AddMemberToProjectDTO) -> vo.ProjectMember:
    return vo.ProjectMember(
        person_id=vo.PersonId(dto.person_id),
        project_id=vo.ProjectId(dto.project_id),
        added_by=vo.UserId(dto.created_by),
    )
