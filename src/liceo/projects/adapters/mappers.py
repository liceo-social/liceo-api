from liceo.infra.domain.entities import AuditInfo

from ..application import dtos, service
from ..domain import entities, vo


def from_row_to_project_coordinator(row: dict) -> vo.ProjectCoordinator:
    return vo.ProjectCoordinator(
        project_id=vo.ProjectId(row["project_id"]),
        user_id=vo.UserId(row["user_id"]),
        is_owner=row["is_owner"],
        created_by=vo.UserId(row["created_by"]),
    )


def from_create_input_to_command(id: vo.ProjectId, input: service.CreateProjectInput):
    return entities.Project.CreateProjectCommand(
        id=id,
        name=input.name,
        description=input.description,
        created_by=input.created_by,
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


def from_create_project_input_to_owner_vo(
    project_id: vo.ProjectId, input: service.CreateProjectInput
):
    return vo.ProjectCoordinator(
        user_id=vo.UserId(input.created_by),
        project_id=project_id,
        created_by=vo.UserId(input.created_by),
        is_owner=True,
    )
