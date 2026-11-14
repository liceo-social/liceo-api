from dataclasses import dataclass

from liceo.infra.domain.vo import Paged
from liceo.labs.db.core import AbstractService, managed_service, transactional
from liceo.labs.sherlock.application.service import EventStoreService
from liceo.security.users.application.dtos import GetUserDTO
from liceo.security.users.application.service import AbstractUsersService

from ..adapters import mappers
from ..application import dtos, repository, service
from ..domain import entities, vo


@dataclass
@managed_service
class DatabaseAwareProjectService(service.ProjectService, AbstractService):
    users: AbstractUsersService
    projects: repository.ProjectRepository
    event_store: EventStoreService

    @transactional()
    def create_project(self, dto: dtos.CreateProjectDTO) -> entities.Project:
        # create entity
        command = mappers.from_create_dto_to_create_command(
            self.projects.generate_id(), dto
        )
        project = entities.Project.create(command)
        # save entity
        saved_project = self.projects.save_project(project)
        # save owner coordinator
        self.add_multiple_coordinators(mappers.from_coordinator_to_dto(project.owner))
        # save event
        self.event_store.append(saved_project)
        # return entity
        return project

    @transactional()
    def add_multiple_coordinators(
        self, dto: dtos.AddMultipleCoordinatorsDTO
    ) -> list[vo.ProjectCoordinator]:
        project = self.projects.find_project_by_id(dto.project_id)

        if not project:
            return

        # coordinator = self.users.get_user(GetUserDTO(dto.user_id))

        # if not coordinator:
        #     return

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
        return self.projects.is_coordinator_in_projects(
            dto.coordinator_id, dto.project_ids
        )

    @transactional()
    def add_multiple_members(
        self, dto: dtos.AddMultipleMembersDTO
    ) -> list[vo.ProjectMember]:
        project = self.projects.find_project_by_id(dto.project_id)

        if not project:
            return

        inserted = self.projects.add_members_to_project(
            project_id=dto.project_id,
            people_ids=dto.people_ids,
            added_by=dto.created_by,
        )

        if inserted:
            project = project.add_members(
                mappers.from_inserted_members_to_cmd(inserted)
            )
            project = self.projects.mark_updated(project)
            self.event_store.append(project)

        return inserted

    @transactional()
    def add_new_member_to_projects(
        self, dto: dtos.AddMemberToProjectsDTO
    ) -> list[vo.ProjectMember]:
        return [
            self.add_multiple_members(
                dtos.AddMultipleMembersDTO(
                    created_by=dto.created_by,
                    people_ids=[dto.person_id],
                    project_id=project_id,
                )
            )
            for project_id in dto.project_ids
        ]
