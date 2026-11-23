from liceo.infra.domain.entities import AuditInfo

from ..application import dtos
from ..domain import entities, vo


def from_row_to_project_coordinator(row: dict) -> vo.ProjectCoordinator:
    return vo.ProjectCoordinator(
        project_id=vo.ProjectId(row["project_id"]),
        user_id=vo.UserId(row["user_id"]),
        is_owner=row["is_owner"],
        created_by=vo.UserId(row["created_by"]),
    )


def from_row_to_project_cycle(row: dict) -> vo.ProjectCycle:
    return vo.ProjectCycle(
        id=vo.ProjectCycleId(row["id"]),
        is_active=row["is_active"],
        active_since=row["active_since"],
        active_until=row["active_until"],
        created_at=row["created_at"],
        created_by=row["created_by"],
        name=row["name"],
        project_id=row["project_id"],
        members=[],
    )


def from_row_to_project(row: dict) -> entities.Project | None:
    print(row)
    if not row:
        return
    project = entities.Project(id=vo.ProjectId(id=row["id"]))
    project._version = row["version"]
    project.name = row["name"]
    project.description = row["description"]
    project.audit = AuditInfo(created_by=vo.UserId(row["created_by"]))
    project.audit.created_at = row["created_at"]

    if row.get("coordinators", None):
        for coordinator in row["coordinators"]:
            project.coordinators.append(from_row_to_project_coordinator(coordinator))

    if row.get("cycles", None):
        for cycle in row["cycles"]:
            project.cycles.append(from_row_to_project_cycle(cycle))

    return project


def from_create_dto_to_create_command(id: vo.ProjectId, dto: dtos.CreateProjectDTO):
    return entities.Project.CreateProjectCommand(
        id=id,
        name=dto.name,
        description=dto.description,
        created_by=dto.created_by,
    )


def from_coordinator_to_dto(vo: vo.ProjectCoordinator):
    return dtos.AddMultipleCoordinatorsDTO(
        is_owner=vo.is_owner,
        user_ids=[vo.user_id.id],
        project_id=vo.project_id.id,
        added_by=vo.created_by.id,
    )


def from_add_coordinator_dto_to_vo(
    dto: dtos.AddMultipleCoordinatorsDTO,
) -> list[vo.ProjectCoordinator]:
    return [
        vo.ProjectCoordinator(
            user_id=vo.UserId(user_id),
            project_id=vo.ProjectId(dto.project_id),
            created_by=vo.UserId(dto.added_by),
            is_owner=dto.is_owner,
        )
        for user_id in dto.user_ids
    ]


def from_add_coordinators_dto_to_command(
    dto: dtos.AddMultipleCoordinatorsDTO,
) -> entities.Project.AddMultipleCoordinatorsCommand:
    return entities.Project.AddMultipleCoordinatorsCommand(
        user_ids=dto.user_ids,
        project_id=dto.project_id,
        is_owner=dto.is_owner,
        added_by=dto.added_by,
    )


def from_add_member_dto_to_cmd(
    dto: dtos.AddMembersDTO,
) -> entities.Project.AddMultipleMembersCommand:
    return entities.Project.AddMultipleMembersCommand(
        project_id=dto.project_id,
        ids=dto.people_ids,
        created_by=dto.created_by,
    )


def from_remove_members_dto_to_cmd(
    dto: dtos.RemoveMembersFromProjectDTO,
) -> entities.Project.RemoveMembersCommand:
    return entities.Project.RemoveMembersCommand(
        removed_by=vo.UserId(dto.removed_by),
        cycle_id=vo.ProjectCycleId(dto.cycle_id),
        ids=[
            vo.ProjectCycleMemberId(member.id, vo.MemberType(member.type.value))
            for member in dto.ids
        ],
    )


def from_remove_coordinators_dto_to_cmd(dto: dtos.RemoveCoordinatorsFromProjectDTO):
    return entities.Project.RemoveCoordinatorsCommand(
        removed_by=vo.UserId(dto.removed_by),
        coordinator_ids=dto.coordinator_ids,
    )


def from_create_project_dto_to_owner_dto(
    project_id: vo.ProjectId, dto: dtos.CreateProjectDTO
):
    return vo.ProjectCoordinator(
        user_id=vo.UserId(dto.created_by),
        project_id=project_id,
        created_by=vo.UserId(dto.created_by),
        is_owner=True,
    )
