from ..application import dtos
from ..domain import entities, vo


def from_remove_members_dto_to_cmd(
    dto: dtos.RemoveMembersFromProjectDTO,
) -> entities.Project.RemoveMembersCommand:
    cycle_id = vo.ProjectCycleId(dto.cycle_id)
    return entities.Project.RemoveMembersCommand(
        removed_by=vo.UserId(dto.removed_by),
        cycle_id=cycle_id,
        ids=[
            vo.ProjectCycleMemberId(
                member.id, cycle_id, vo.MemberType(member.type.value)
            )
            for member in dto.ids
        ],
    )


def from_remove_coordinators_dto_to_cmd(dto: dtos.RemoveCoordinatorsFromProjectDTO):
    return entities.Project.RemoveCoordinatorsCommand(
        removed_by=vo.UserId(dto.removed_by),
        coordinator_ids=dto.coordinator_ids,
    )
