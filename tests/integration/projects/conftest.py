import pytest

from liceo.labs.db.core import (
    ConnectionFactory,
    ConnectionManagerFactory,
    TransactionManagerFactory,
)
from liceo.labs.sherlock.application.service import EventStoreService
from liceo.projects.adapters.repository import SQLProjectRepository
from liceo.projects.adapters.service import DatabaseAwareProjectService
from liceo.projects.application import service
from liceo.security.users.application.service import AbstractUsersService


@pytest.fixture(scope="module")
def project_service(
    connection_factory: ConnectionFactory,
    connection_manager_factory: ConnectionManagerFactory,
    transaction_factory: TransactionManagerFactory,
    event_store: EventStoreService,
    users_service: AbstractUsersService,
) -> service.ProjectService:
    return DatabaseAwareProjectService(
        connection_manager_factory=connection_manager_factory,
        transaction_manager_factory=transaction_factory,
        event_store=event_store,
        projects=SQLProjectRepository(connection_factory),
        users=users_service,
    )
