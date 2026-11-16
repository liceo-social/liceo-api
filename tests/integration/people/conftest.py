import pytest

from liceo.labs.db.core import (
    ConnectionFactory,
    ConnectionManagerFactory,
    TransactionManagerFactory,
)
from liceo.labs.sherlock.application.service import EventStoreService
from liceo.people.adapters.repository import SQLPersonRepository
from liceo.people.adapters.service import DatabasePersonService
from liceo.people.application.service import PersonService
from liceo.projects.adapters.repository import SQLProjectRepository
from liceo.projects.adapters.service import DatabaseAwareProjectService
from liceo.projects.application.dtos import CreateProjectDTO
from liceo.projects.application.service import ProjectService
from liceo.security.users.adapters.repositories import SQLUsersRepository
from liceo.security.users.adapters.service import UsersService
from liceo.security.users.application.repository import UsersRepository
from liceo.security.users.application.service import AbstractUsersService
from liceo.storage.application.storage import Storage

from .fixtures import ProjectFixture


@pytest.fixture(scope="module")
def users_service(
    connection_factory: ConnectionFactory,
    connection_manager_factory: ConnectionManagerFactory,
    transaction_factory: TransactionManagerFactory,
    event_store: EventStoreService,
) -> AbstractUsersService:
    users_service = UsersService(
        transaction_manager_factory=transaction_factory,
        connection_manager_factory=connection_manager_factory,
        tokens=None,
        images=None,
        security=None,
        notifications=None,
        event_store=event_store,
        users=SQLUsersRepository(factory=connection_factory),
    )

    return users_service


@pytest.fixture(scope="module")
def project_service(
    connection_factory: ConnectionFactory,
    connection_manager_factory: ConnectionManagerFactory,
    transaction_factory: TransactionManagerFactory,
    event_store: EventStoreService,
    users_service: AbstractUsersService,
) -> ProjectService:
    return DatabaseAwareProjectService(
        connection_manager_factory=connection_manager_factory,
        transaction_manager_factory=transaction_factory,
        event_store=event_store,
        projects=SQLProjectRepository(connection_factory),
        users=users_service,
    )


@pytest.fixture(scope="module")
def person_service(
    connection_factory: ConnectionFactory,
    connection_manager_factory: ConnectionManagerFactory,
    transaction_factory: TransactionManagerFactory,
    event_store: EventStoreService,
    storage: Storage,
    project_service: ProjectService,
) -> PersonService:
    return DatabasePersonService(
        transaction_manager_factory=transaction_factory,
        connection_manager_factory=connection_manager_factory,
        repository=SQLPersonRepository(factory=connection_factory),
        storage=storage,
        projects=project_service,
        event_store=event_store,
    )


@pytest.fixture()
def project_fixture(
    admin_user_id: str, project_service: ProjectService
) -> ProjectFixture:
    project = project_service.create_project(
        CreateProjectDTO(
            name="default_project",
            description="the default project",
            created_by=admin_user_id,
        )
    )
    fixture = ProjectFixture(id=project.id.id, created_by=project.created_by.id)

    return fixture
