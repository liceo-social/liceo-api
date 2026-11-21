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

from ..adapters import mappers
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
    def create_project(self, dto: dtos.CreateProjectDTO) -> entities.Project:
        # create entity
        command = mappers.from_create_dto_to_create_command(
            id=self.projects.generate_id(), dto=dto
        )
        project = entities.Project.create(command)
        # save entity
        saved_project = self.projects.save_project(project)
        # save owner coordinator
        self.projects.add_coordinators_to_project(
            coordinators=[mappers.from_create_project_dto_to_owner_dto(project.id, dto)]
        )
        # save event
        self.event_store.append(saved_project)
        # return entity
        return project

    @transactional()
    def add_cycle(self, dto: dtos.AddProjectCycleDTO) -> vo.ProjectCycleId:
        project = self.load(vo.ProjectId(dto.project_id))

        if not project:
            raise errors.ProjectNotFoundError()

        if dto.is_active:
            self.projects.update_cycles_to_not_active(project_id=project.id)

        return self.projects.add_cycle(
            project_id=dto.project_id,
            name=dto.name,
            is_active=dto.is_active,
            added_by=dto.added_by,
        )

    def load_cycle(self, id: vo.ProjectCycleId) -> vo.ProjectCycle:
        return self.projects.load_cycle(id.id)

    @transactional()
    def add_multiple_coordinators(
        self, dto: dtos.AddMultipleCoordinatorsDTO
    ) -> list[vo.ProjectCoordinator]:
        project = self.projects.find_project_by_id(dto.project_id)

        if not project:
            raise errors.ProjectNotFoundError()

        if not self.is_coordinator_in_projects(
            dtos.IsCoordinatorInProjectsDTO(
                coordinator_id=dto.added_by, project_ids=[project.id.id]
            )
        ):
            raise errors.UserIsNotACoordinator()

        # domain entity updated
        project = project.add_coordinators(
            mappers.from_add_coordinators_dto_to_command(dto)
        )
        # materialize update in aggregation table
        project = self.projects.mark_updated(project)
        # dump events
        self.event_store.append(project)
        # adding new coordinator in the database
        return self.projects.add_coordinators_to_project(
            mappers.from_add_coordinator_dto_to_vo(dto)
        )

    def filter_projects(self, dto: dtos.FilterProjectsDTO) -> Paged[entities.Project]:
        return self.projects.filter_projects_by_name(
            name=dto.name, pagination=dto.pagination
        )

    def find_all_coordinators_by_project_ids(
        self, dto: dtos.FindAllCoordinatorsByProjectIdsDTO
    ) -> Paged[vo.ProjectCoordinator]:
        return self.projects.find_all_coordinators_by_project_ids(dto.projects)

    def is_coordinator_in_projects(self, dto: dtos.IsCoordinatorInProjectsDTO) -> bool:
        return self.is_coordinator_in_projects_port.is_coordinator_in_projects(
            IsCoordinatorInProjectsInput(
                coordinator_id=dto.coordinator_id, project_ids=dto.project_ids
            )
        ).is_in_projects

    @transactional()
    def add_members(self, dto: dtos.AddMembersDTO) -> list[vo.ProjectCycleMember]:
        project = self.projects.find_project_by_id(dto.project_id)

        if not project:
            raise errors.ProjectNotFoundError()

        # TODO: in PROJECT I should be only storing cycle ids
        if vo.ProjectCycleId(dto.cycle_id) not in [
            cycle.id for cycle in project.cycles
        ]:
            raise errors.CycleNotFoundError()

        if not self.is_coordinator_in_projects(
            dtos.IsCoordinatorInProjectsDTO(
                coordinator_id=dto.created_by, project_ids=[project.id.id]
            )
        ):
            raise errors.UserIsNotACoordinator()

        inserted = self.projects.add_members_to_cycle(
            project_id=dto.project_id,
            cycle_id=dto.cycle_id,
            ids=[vo.ProjectCycleMemberId(id.id, id.type.value) for id in dto.ids],
            added_by=dto.created_by,
        )

        if inserted:
            project = project.add_members(
                entities.Project.AddMultipleMembersCommand(
                    cycle_id=dto.cycle_id,
                    ids=inserted,
                    created_by=inserted[0].added_by.id,
                )
            )
            project = self.projects.mark_updated(project)
            self.event_store.append(project)

        return inserted

    @transactional()
    def add_person_to_projects(
        self, dto: dtos.AddPersonToProjectsDTO
    ) -> list[vo.ProjectCycleMember]:
        return [
            vo.ProjectCycleMember(
                person_id=dto.person_id,
                project_id=project_added_id,
                added_by=dto.created_by,
            )
            for project_added_id in self.add_member_to_projects_port.add_member_to_projects(
                AddMemberToProjectsInput(
                    person_id=dto.person_id,
                    project_ids=dto.project_ids,
                    added_by=dto.created_by,
                )
            ).projects
        ]

    @transactional()
    def remove_members_from_project(
        self, dto: dtos.RemoveMembersFromProjectDTO
    ) -> list[vo.ProjectCycleMember]:
        project = self.projects.find_project_by_id(dto.project_id)

        # silently end if no project is found
        if not project:
            raise errors.ProjectNotFoundError()

        # if removed_by is not a coordinator of the project
        if not self.is_coordinator_in_projects(
            dtos.IsCoordinatorInProjectsDTO(
                coordinator_id=dto.removed_by, project_ids=[project.id.id]
            )
        ):
            raise errors.UserIsNotACoordinator()

        # modify domain entity
        project = project.remove_members(mappers.from_remove_members_dto_to_cmd(dto))
        # persist change in entity
        self.projects.mark_updated(project)
        # update event sourcing
        self.event_store.append(project)
        # persist removal from project
        removed_members = self.projects.remove_members_from_project(
            dto.project_id, dto.people_ids, dto.removed_by
        )

        return [
            vo.ProjectCycleMember(
                project_id=vo.ProjectId(dto.project_id),
                person_id=member.person_id,
                added_by=vo.UserId(dto.removed_by),
            )
            for member in removed_members
        ]

    def remove_coordinators_from_project(
        self, dto: dtos.RemoveCoordinatorsFromProjectDTO
    ) -> list[vo.ProjectCoordinator]:
        project = self.load(vo.ProjectId(dto.project_id))

        if not project:
            raise errors.ProjectNotFoundError()

        if not self.is_coordinator_in_projects_port.is_coordinator_in_projects(
            IsCoordinatorInProjectsInput(
                coordinator_id=dto.removed_by, project_ids=[dto.project_id]
            )
        ):
            raise errors.UserIsNotACoordinator()

        # remove coordinators from entity
        project = project.remove_coordinators(
            mappers.from_remove_coordinators_dto_to_cmd(dto)
        )
        # update the entity
        self.projects.mark_updated(project)
        # update event sourcing
        self.event_store.append(project)
        # remove coordinators from database
        return self.projects.remove_coordinators_from_project(
            project_id=dto.project_id,
            coordinator_ids=dto.coordinator_ids,
            removed_by=dto.removed_by,
        )
