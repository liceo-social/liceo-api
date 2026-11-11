from liceo.infra.domain.entities import AuditInfo
from ..domain import vo, entities
from ..application import dtos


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


def from_row_to_project_coordinator(row: dict) -> entities.ProjectCoordinator:
    coordinator = entities.ProjectCoordinator(vo.ProjectCoordinatorId(row["id"]))
    coordinator._version = row["version"]
    coordinator.project = vo.ProjectId(row["project_id"])
    coordinator.user = vo.UserId(row["user_id"])
    coordinator.is_owner = row["is_owner"]
    coordinator.audit = AuditInfo(created_by=vo.UserId(row["created_by"]))
    coordinator.audit.created_at = row["created_at"]
    return coordinator


def from_create_dto_to_create_command(dto: dtos.CreateProjectDTO):
    return entities.Project.CreateProjectCommand(
        name=dto.name,
        description=dto.description,
        created_by=dto.created_by,
    )

def from_coordinator_to_dto(vo: vo.ProjectCoordinator):
    return dtos.AddCoordinatorToProjectDTO(
        is_owner=vo.is_owner,
        user_id=vo.id,
        project_id=vo.project_id,
        added_by=vo.created_by,
    )