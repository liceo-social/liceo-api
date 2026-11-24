from ..application import dtos
from ..domain import entities, vo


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
