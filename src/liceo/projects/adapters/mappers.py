from ..application import dtos, service
from ..domain import entities, vo


def from_remove_members_input_to_cmd(
    input: service.RemoveMembersFromProjectInput,
) -> entities.Project.RemoveMembersCommand:
    cycle_id = vo.ProjectCycleId(input.cycle_id)
    return entities.Project.RemoveMembersCommand(
        removed_by=vo.UserId(input.removed_by),
        cycle_id=cycle_id,
        ids=[
            vo.ProjectCycleMemberId(
                member.id, cycle_id, vo.MemberType(member.type.value)
            )
            for member in input.ids
        ],
    )


def from_remove_coordinators_dto_to_cmd(dto: dtos.RemoveCoordinatorsFromProjectDTO):
    return entities.Project.RemoveCoordinatorsCommand(
        removed_by=vo.UserId(dto.removed_by),
        coordinator_ids=dto.coordinator_ids,
    )
