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
from ..domain.entities import Project
from ..domain.vo import MemberType, ProjectCycleMember, ProjectCycleMemberId, UserId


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
                Project.AddMultipleMembersCommand(
                    cycle_id=project.active_cycle_id_str,
                    ids=[
                        ProjectCycleMemberId(
                            input.person_id, project.active_cycle.id, MemberType.PERSON
                        )
                    ],
                    created_by=input.added_by,
                )
            )
            project = self.projects.mark_updated(project)
            self.event_store.append(project)
            members = [
                ProjectCycleMember(
                    id=ProjectCycleMemberId(
                        input.person_id, project.active_cycle.id, type=MemberType.PERSON
                    ),
                    added_by=UserId(input.added_by),
                )
            ]
            members_result.append(
                AddedMemberId(
                    input.person_id,
                    project.active_cycle.id.id,
                    type=MemberType.PERSON.value,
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
