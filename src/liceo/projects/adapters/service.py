from dataclasses import dataclass
from liceo.infra.domain.vo import Paged
from liceo.labs.db.core import AbstractService, managed_service, transactional
from liceo.labs.sherlock.application.service import EventStoreService
from liceo.security.users.application.service import AbstractUsersService
from liceo.security.users.application.dtos import GetUserDTO
from liceo.projects.application.dtos import (
    AddCoordinatorToProjectDTO,
    AddMemberToProjectDTO,
    CreateProjectDTO,
    FilterProjectsDTO,
    FindAllCoordinatorsByProjectIdsDTO,
    IsCoordinatorInProjectsDTO,
    AddMemberToProjectsDTO,
)
from ..application.repository import (
    ProjectRepository,
    ProjectMemberRepository,
    ProjectCoordinatorRepository,
)
from ..application.service import ProjectService
from ..domain import entities, vo
from ..adapters import mappers


@dataclass
@managed_service
class DatabaseAwareProjectService(ProjectService, AbstractService):
    projects: ProjectRepository
    project_members: ProjectMemberRepository
    project_coordinators: ProjectCoordinatorRepository
    users: AbstractUsersService
    event_store: EventStoreService

    @transactional()
    def create_project(self, dto: CreateProjectDTO) -> entities.Project:
        # create entity
        command = mappers.from_create_dto_to_create_command(
            self.projects.generate_id(), dto
        )
        project = entities.Project.create(command)
        # save entity
        saved_project = self.projects.save_project(project)
        # save owner coordinator
        self.add_coordinator(mappers.from_coordinator_to_dto(project.owner))
        # save event
        self.event_store.append(saved_project)
        # return entity
        return project

    @transactional()
    def add_coordinator(
        self, dto: AddCoordinatorToProjectDTO
    ) -> vo.ProjectCoordinator | None:
        project = self.projects.find_project_by_id(dto.project_id)

        if not project:
            return

        coordinator = self.users.get_user(GetUserDTO(dto.user_id))

        if not coordinator:
            return

        # domain entity updated
        project = project.add_coordinator(
            mappers.from_add_coordinator_dto_to_command(dto)
        )
        # materialize update in aggregation table
        project = self.projects.mark_updated(project)
        # dump events
        self.event_store.append(project)
        # adding new coordinator in the database
        return self.projects.save_project_coordinator(
            mappers.from_add_coordinator_dto_to_vo(dto)
        )

    def filter_projects(self, dto: FilterProjectsDTO) -> Paged[entities.Project]:
        return self.projects.filter_projects_by_name(
            name=dto.name, pagination=dto.pagination
        )

    @transactional()
    def add_new_member(
        self, dto: AddMemberToProjectDTO
    ) -> entities.ProjectMembership | None:
        project = self.projects.find_project_by_id(dto.project_id)

        if not project:
            return

        project_membership = entities.ProjectMembership.create(
            entities.ProjectMembership.CreateMembershipCommand(
                id=self.project_members.generate_id(),
                project_id=dto.project_id,
                person_id=dto.person_id,
                created_by=dto.created_by,
            )
        )
        self.project_members.save_project_membership(project_membership)
        self.event_store.append(project_membership)
        return project_membership

    @transactional()
    def add_new_member_to_projects(
        self, dto: AddMemberToProjectsDTO
    ) -> list[entities.ProjectMembership]:
        return [
            self.add_new_member(
                AddMemberToProjectDTO(
                    created_by=dto.created_by,
                    person_id=dto.person_id,
                    project_id=project_id,
                )
            )
            for project_id in dto.project_ids
        ]

    def find_all_coordinators_by_project_ids(
        self, dto: FindAllCoordinatorsByProjectIdsDTO
    ) -> Paged[vo.ProjectCoordinator]:
        return self.project_coordinators.find_all_coordinators_by_project_ids(
            dto.projects
        )

    def is_coordinator_in_projects(self, dto: IsCoordinatorInProjectsDTO) -> bool:
        return self.project_coordinators.is_coordinator_in_projects(
            dto.coordinator_id, dto.project_ids
        )
