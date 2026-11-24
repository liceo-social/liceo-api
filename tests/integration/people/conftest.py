from dataclasses import dataclass

import pytest

from liceo.contracts.projects import (
    AddMemberToProjectsPort,
    IsCoordinatorInProjectsPort,
)
from liceo.labs.db.core import (
    ConnectionFactory,
    ConnectionManagerFactory,
    TransactionManagerFactory,
)
from liceo.labs.sherlock.application.service import EventStoreService
from liceo.people.adapters.repository import SQLPersonRepository
from liceo.people.adapters.service import DatabasePersonService
from liceo.people.application.service import PersonService
from liceo.projects.adapters.ports import (
    AddMemberToProjectsPortImpl,
    IsCoordinatorInProjectsPortImpl,
)
from liceo.projects.adapters.repository import SQLProjectRepository
from liceo.projects.adapters.service import DatabaseAwareProjectService
from liceo.projects.application.dtos import AddProjectCycleDTO
from liceo.projects.application.repository import ProjectRepository
from liceo.projects.application.service import ProjectService, CreateProjectInput
from liceo.security.users.application.service import AbstractUsersService
from liceo.storage.application.storage import Storage


@dataclass
class ProjectFixture:
    id: str
    created_by: str


@pytest.fixture(scope="module")
def project_repository(
    connection_factory: ConnectionFactory,
) -> ProjectRepository:
    return SQLProjectRepository(connection_factory)


@pytest.fixture(scope="module")
def add_member_to_projects_port(
    project_repository: ProjectRepository, event_store: EventStoreService
) -> AddMemberToProjectsPort:
    return AddMemberToProjectsPortImpl(
        projects=project_repository, event_store=event_store
    )


@pytest.fixture(scope="module")
def is_coordinator_in_projects_port(
    project_repository: ProjectRepository,
) -> IsCoordinatorInProjectsPort:
    return IsCoordinatorInProjectsPortImpl(projects=project_repository)


@pytest.fixture(scope="module")
def project_service(
    connection_manager_factory: ConnectionManagerFactory,
    transaction_factory: TransactionManagerFactory,
    event_store: EventStoreService,
    users_service: AbstractUsersService,
    add_member_to_projects_port: AddMemberToProjectsPort,
    is_coordinator_in_projects_port: IsCoordinatorInProjectsPort,
    project_repository: ProjectRepository,
) -> ProjectService:
    return DatabaseAwareProjectService(
        connection_manager_factory=connection_manager_factory,
        transaction_manager_factory=transaction_factory,
        event_store=event_store,
        projects=project_repository,
        add_member_to_projects_port=add_member_to_projects_port,
        is_coordinator_in_projects_port=is_coordinator_in_projects_port,
        users=users_service,
    )


@pytest.fixture(scope="module")
def person_service(
    connection_factory: ConnectionFactory,
    connection_manager_factory: ConnectionManagerFactory,
    transaction_factory: TransactionManagerFactory,
    event_store: EventStoreService,
    storage: Storage,
    add_member_to_projects_port: AddMemberToProjectsPort,
    is_coordinator_in_projects_port: IsCoordinatorInProjectsPort,
) -> PersonService:
    return DatabasePersonService(
        transaction_manager_factory=transaction_factory,
        connection_manager_factory=connection_manager_factory,
        repository=SQLPersonRepository(factory=connection_factory),
        storage=storage,
        add_member_to_projects_port=add_member_to_projects_port,
        is_coordinator_in_projects_port=is_coordinator_in_projects_port,
        event_store=event_store,
    )


@pytest.fixture()
def project_fixture(
    admin_user_id: str, project_service: ProjectService
) -> ProjectFixture:
    project = project_service.create_project(
        CreateProjectInput(
            name="default_project",
            description="the default project",
            created_by=admin_user_id,
        )
    )
    project_service.add_cycle(
        AddProjectCycleDTO(
            project_id=project.id.id,
            added_by=admin_user_id,
            name="default",
            is_active=True,
        )
    )
    fixture = ProjectFixture(id=project.id.id, created_by=project.created_by.id)

    return fixture
