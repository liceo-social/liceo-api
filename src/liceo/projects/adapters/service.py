from dataclasses import dataclass

from liceo.contracts.projects import (
    AddMemberToProjectsInput,
    AddMemberToProjectsPort,
    IsCoordinatorInProjectsInput,
    IsCoordinatorInProjectsPort,
)
from liceo.infra.domain.vo import Paged
from liceo.labs.db.core import AbstractService, managed_service, transactional
from liceo.labs.sherlock.application.service import EventStoreService
from liceo.security.users.application.service import AbstractUsersService

from ..application import dtos, repository, service
from ..domain import entities, errors, vo


@dataclass
@managed_service
class DatabaseAwareProjectService(service.ProjectService, AbstractService):
    users: AbstractUsersService
    projects: repository.ProjectRepository
    event_store: EventStoreService
    add_member_to_projects_port: AddMemberToProjectsPort
    is_coordinator_in_projects_port: IsCoordinatorInProjectsPort

    def load(self, project_id: vo.ProjectId) -> entities.Project | None:
        return self.projects.find_project_by_id(project_id.id)

    @transactional()
    def create_project(self, input: service.CreateProjectInput) -> entities.Project:
        # create entity
        command = entities.Project.CreateProjectCommand(
            id=self.projects.generate_id(),
            initial_cycle_id=self.projects.generate_cycle_id(),
            name=input.name,
            description=input.description,
            created_by=input.created_by,
        )
        project = entities.Project.create(command)
        # save entity
        saved_project = self.projects.save_project(project)
        # save owner coordinator
        self.projects.add_coordinators_to_project(project.coordinators)
        # save cycle
        self.projects.add_cycle(project.active_cycle)
        # save event
        self.event_store.append(saved_project)
        # return entity
        return project

    def _check_project_exists(self, project: entities.Project):
        if not project:
            raise errors.ProjectNotFoundError()

    # TODO: delete because this should be in project entity logic
    def _check_coordinator_is_in_project(self, id: str, project_id: str):
        if not self.is_coordinator_in_projects_port.is_coordinator_in_projects(
            IsCoordinatorInProjectsInput(coordinator_id=id, project_ids=[project_id])
        ):
            raise errors.UserIsNotACoordinator()

    @transactional()
    def add_cycle(self, input: service.AddProjectCycleInput) -> vo.ProjectCycleId:
        project = self.load(vo.ProjectId(input.project_id))

        self._check_project_exists(project)

        if input.is_active:
            self.projects.update_cycles_to_not_active(project.id)

        # adding project cycle to entity
        project = project.add_project_cycle(
            entities.Project.AddProjectCycleCommand(
                id=vo.ProjectCycleId(self.projects.generate_id().id),
                name=input.name,
                is_active=input.is_active,
                created_by=vo.UserId(input.added_by),
            )
        )
        # update events
        self.projects.mark_updated(project)
        self.event_store.append(project)
        # persist cycle
        return self.projects.add_cycle(project.last_added_cycle)

    def load_cycle(self, id: vo.ProjectCycleId) -> vo.ProjectCycle:
        return self.projects.load_cycle(id)

    @transactional()
    def add_multiple_coordinators(
        self, input: service.AddMultipleCoordinatorsInput
    ) -> list[vo.ProjectCoordinator]:
        project = self.projects.find_project_by_id(input.project_id)
        # check project exists
        self._check_project_exists(project)
        # TODO: it should be in entity logic
        self._check_coordinator_is_in_project(input.added_by, input.project_id)
        # domain entity updated
        project = project.add_coordinators(
            entities.Project.AddMultipleCoordinatorsCommand(
                user_ids=input.user_ids,
                project_id=input.project_id,
                is_owner=input.is_owner,
                added_by=input.added_by,
            )
        )
        # materialize update in aggregation table
        project = self.projects.mark_updated(project)
        # dump events
        self.event_store.append(project)
        # adding new coordinator in the database
        return self.projects.add_coordinators_to_project(project.coordinators)

    def filter_projects(
        self, input: service.FilterProjectsInput
    ) -> Paged[entities.Project]:
        return self.projects.filter_projects(
            dtos.FilterProjectsDTO(name=input.name, pagination=input.pagination)
        )

    def find_all_coordinators_by_project_ids(
        self, input: service.FindAllProjectCoordinatorsInput
    ) -> Paged[vo.ProjectCoordinator]:
        return self.projects.find_all_coordinators_by_project_ids(
            input.get_project_ids_as_vo()
        )

    @transactional()
    def add_members(
        self, input: service.AddMembersInput
    ) -> list[vo.ProjectCycleMember]:
        # getting project
        project = self.projects.find_project_by_id(input.project_id)
        # check project exists
        self._check_project_exists(project)
        # adding members to project
        project = project.add_members(
            entities.Project.AddMultipleMembersCommand(
                cycle_id=input.cycle_id,
                ids=input.get_member_ids(),
                created_by=input.created_by,
            )
        )

        # persisting to database
        project = self.projects.mark_updated(project)
        self.event_store.append(project)
        return self.projects.add_members_to_cycle(input.get_members())

    @transactional()
    def add_person_to_projects(
        self, input: service.AddPersonToProjectsInput
    ) -> list[vo.ProjectCycleMember]:
        result = self.add_member_to_projects_port.add_member_to_projects(
            AddMemberToProjectsInput(
                person_id=input.person_id,
                project_ids=input.project_ids,
                added_by=input.created_by,
            )
        )

        if not result.success:
            return []

        return [
            vo.ProjectCycleMember(
                id=vo.ProjectCycleMemberId(
                    input.person_id,
                    vo.ProjectCycleId(member_added.cycle),
                    vo.MemberType.PERSON,
                ),
                added_by=vo.UserId(input.created_by),
            )
            for member_added in result.members
        ]

    @transactional()
    def remove_members(
        self, input: service.RemoveMembersFromProjectInput
    ) -> list[vo.ProjectCycleMember]:
        project = self.projects.find_project_by_id(input.project_id)
        # silently end if no project is found
        self._check_project_exists(project)
        # modify domain entity
        project = project.remove_members(input.to_remove_members_command())
        # persist change in entity
        self.projects.mark_updated(project)
        # update event sourcing
        self.event_store.append(project)
        # persist removal from project
        return self.projects.remove_members_from_cycle(
            project_id=input.project_id,
            cycle_id=input.cycle_id,
            ids=input.get_cycle_member_ids(),
            removed_by=input.removed_by,
        )

    def remove_coordinators_from_project(
        self, input: service.RemoveCoordinatorsFromProjectInput
    ) -> list[vo.ProjectCoordinator]:
        project = self.load(vo.ProjectId(input.project_id))
        # silently end if no project is found
        self._check_project_exists(project)
        # remove coordinators from entity
        project = project.remove_coordinators(
            entities.Project.RemoveCoordinatorsCommand(
                removed_by=vo.UserId(input.removed_by),
                coordinator_ids=input.coordinator_ids,
            )
        )
        # update the entity
        self.projects.mark_updated(project)
        # update event sourcing
        self.event_store.append(project)
        # remove coordinators from database
        return self.projects.remove_coordinators_from_project(
            project_id=input.project_id,
            coordinator_ids=input.coordinator_ids,
            removed_by=input.removed_by,
        )
