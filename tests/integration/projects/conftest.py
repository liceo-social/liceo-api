from dataclasses import dataclass
from datetime import datetime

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
from liceo.people.application.dtos import CreatePersonDTO
from liceo.people.application.service import PersonService
from liceo.people.domain.vo import Genre, Sex
from liceo.projects.adapters.ports import (
    AddMemberToProjectsPortImpl,
    IsCoordinatorInProjectsPortImpl,
)
from liceo.projects.adapters.repository import SQLProjectRepository
from liceo.projects.adapters.service import DatabaseAwareProjectService
from liceo.projects.application import repository, service
from liceo.projects.application.dtos import CreateProjectDTO, AddProjectCycleDTO
from liceo.security.users.application.service import AbstractUsersService
from liceo.storage.application.storage import Storage


@pytest.fixture(scope="module")
def project_repository(
    connection_factory: ConnectionFactory,
) -> repository.ProjectRepository:
    return SQLProjectRepository(connection_factory)


@pytest.fixture(scope="module")
def add_member_to_projects_port(
    project_repository: repository.ProjectRepository, event_store: EventStoreService
) -> AddMemberToProjectsPort:
    return AddMemberToProjectsPortImpl(
        projects=project_repository, event_store=event_store
    )


@pytest.fixture(scope="module")
def is_coordinator_in_projects_port(
    project_repository: repository.ProjectRepository,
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
    project_repository: repository.ProjectRepository,
) -> service.ProjectService:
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
    add_member_to_projects_port: AddMemberToProjectsPort,
    is_coordinator_in_projects_port: IsCoordinatorInProjectsPort,
    storage: Storage,
) -> PersonService:
    return DatabasePersonService(
        connection_manager_factory=connection_manager_factory,
        transaction_manager_factory=transaction_factory,
        repository=SQLPersonRepository(factory=connection_factory),
        event_store=event_store,
        storage=storage,
        is_coordinator_in_projects_port=is_coordinator_in_projects_port,
        add_member_to_projects_port=add_member_to_projects_port,
    )


@dataclass
class CreatedPersonFixture:
    id: str
    created_by: str


@pytest.fixture()
def created_person_fixture(
    admin_user_id: str,
    project_service: service.ProjectService,
    person_service: PersonService,
) -> CreatedPersonFixture:
    initial_project = project_service.create_project(
        CreateProjectDTO(
            name="Initial Project", description="description", created_by=admin_user_id
        )
    )

    project_service.add_cycle(
        AddProjectCycleDTO(
            project_id=initial_project.id.id,
            added_by=admin_user_id,
            name="default",
            is_active=True,
        )
    )

    person = person_service.save_person(
        CreatePersonDTO(
            name="Name",
            surname="Surname",
            birthdate=datetime.now(),
            alias="Alias",
            sex=Sex.MALE,
            genre=Genre.HETERO,
            responsible=admin_user_id,
            official_id_type="DNI",
            official_id_value="3",
            official_id_expiration_date=datetime.now(),
            emergency_contact_notes="notes",
            emergency_contact_relationship="FAMILY",
            emergency_contact_type="PHONE",
            emergency_contact_value="3333333",
            projects=[initial_project.id.id],
            created_by=admin_user_id,
        )
    )

    return CreatedPersonFixture(person.id.id, created_by=admin_user_id)
