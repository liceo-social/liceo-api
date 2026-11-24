from ..application import dtos
from ..domain import entities, vo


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
