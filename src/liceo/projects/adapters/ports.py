from dataclasses import dataclass

from liceo.contracts.projects import (
    AddedMemberId,
    AddMemberToProjectsInput,
    AddMemberToProjectsPort,
    AddMemberToProjectsResult,
    IsCoordinatorInProjectsInput,
    IsCoordinatorInProjectsPort,
    IsCoordinatorInProjectsResult,
)
from liceo.labs.sherlock.application.service import EventStoreService

from ..application.repository import ProjectRepository
from ..domain import vo, commands


@dataclass
class AddMemberToProjectsPortImpl(AddMemberToProjectsPort):
    projects: ProjectRepository
    event_store: EventStoreService

    def add_member_to_projects(self, input: AddMemberToProjectsInput):
        is_coordinator_allowed = self.projects.is_coordinator_in_projects(
            input.added_by, input.project_ids
        )

        if not is_coordinator_allowed:
            return AddMemberToProjectsResult(
                success=False, error="not allowed", members=[]
            )

        members_result = []
        for project_id in input.project_ids:
            project = self.projects.find_project_by_id(id=project_id)
            project = project.add_members(
                commands.AddMultipleMembersCommand(
                    cycle_id=project.active_cycle_id_str,
                    ids=[
                        vo.ProjectCycleMemberId(
                            input.person_id,
                            project.active_cycle.id,
                            vo.MemberType.PERSON,
                        )
                    ],
                    created_by=input.added_by,
                )
            )
            project = self.projects.mark_updated(project)
            self.event_store.append(project)
            members = [
                vo.ProjectCycleMember(
                    id=vo.ProjectCycleMemberId(
                        input.person_id,
                        project.active_cycle.id,
                        type=vo.MemberType.PERSON,
                    ),
                    added_by=vo.UserId(input.added_by),
                )
            ]
            members_result.append(
                AddedMemberId(
                    input.person_id,
                    project.active_cycle.id.id,
                    type=vo.MemberType.PERSON.value,
                )
            )
            self.projects.add_members_to_cycle(members)

        return AddMemberToProjectsResult(success=True, members=members_result)


@dataclass
class IsCoordinatorInProjectsPortImpl(IsCoordinatorInProjectsPort):
    projects: ProjectRepository

    def is_coordinator_in_projects(
        self, input: IsCoordinatorInProjectsInput
    ) -> IsCoordinatorInProjectsResult:
        is_in_projects = self.projects.is_coordinator_in_projects(
            input.coordinator_id, input.project_ids
        )

        return IsCoordinatorInProjectsResult(
            success=True, is_in_projects=is_in_projects
        )
