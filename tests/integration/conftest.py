import pytest

from liceo.infra.adapters.di import MigrationLoader, SQLAlchemyConnectionFactory
from liceo.infra.domain.vo import DatabaseConfig, FileConfig, LiceoConfiguration
from liceo.labs.db.core import (
    ConnectionFactory,
    ConnectionManagerFactory,
    TransactionManager,
    TransactionManagerFactory,
)
from liceo.labs.sherlock.adapters.repository import SQLEventStoreRepository
from liceo.labs.sherlock.adapters.service import DatabaseEventStoreService
from liceo.labs.sherlock.application.service import EventStoreService
from liceo.security.users.adapters.repositories import SQLUsersRepository
from liceo.security.users.adapters.service import UsersService
from liceo.security.users.application.dtos import (
    SendResetPasswordMessageByMailDTO,
)
from liceo.security.users.application.service import (
    AbstractUsersService,
    UserNotificationService,
)
from liceo.security.users.domain.entities import User
from liceo.storage.adapters.storage import LocalStorage
from liceo.storage.application.storage import Storage


@pytest.fixture(scope="session")
def configuration() -> LiceoConfiguration:
    return LiceoConfiguration(
        db=DatabaseConfig(name="liceo-test", host="postgres-test"),
        file=FileConfig(root_path="/tmp/liceo"),
    )


@pytest.fixture(scope="session")
def connection_factory(configuration: LiceoConfiguration) -> ConnectionFactory:
    return SQLAlchemyConnectionFactory(database_config=configuration.db)


@pytest.fixture(scope="session")
def connection_manager_factory(
    connection_factory: ConnectionFactory,
) -> ConnectionManagerFactory:
    return ConnectionManagerFactory(connection_factory=connection_factory)


@pytest.fixture(scope="session")
def transaction_factory(
    connection_factory: ConnectionFactory,
) -> TransactionManagerFactory:
    return TransactionManagerFactory(connection_factory)


@pytest.fixture(scope="session")
def storage(configuration: LiceoConfiguration) -> Storage:
    return LocalStorage(configuration=configuration.file)


@pytest.fixture(scope="session")
def event_store(
    connection_factory: ConnectionFactory,
    connection_manager_factory: ConnectionManagerFactory,
    transaction_factory: TransactionManagerFactory,
) -> EventStoreService:
    return DatabaseEventStoreService(
        connection_manager_factory=connection_manager_factory,
        transaction_manager_factory=transaction_factory,
        events=SQLEventStoreRepository(factory=connection_factory),
    )


@pytest.fixture(scope="session", autouse=True)
def database_manager(connection_factory: ConnectionFactory):
    print("creating test database")
    migrations = MigrationLoader(connection_factory=connection_factory)
    migrations.apply()
    yield
    print("dropping test database")


@pytest.fixture(autouse=True, scope="function")
def transaction_rollback_on_every_test(connection_factory: ConnectionFactory):
    manager = TransactionManager(connection_factory=connection_factory)
    conn = manager.__enter__()

    yield conn

    manager.force_rollback()


class MockedNotificationService(UserNotificationService):
    def send_activation_message(self, user: User) -> User:
        pass

    def send_reset_password_message(self, dto: SendResetPasswordMessageByMailDTO):
        pass


@pytest.fixture(scope="session")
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
        notifications=MockedNotificationService(),
        event_store=event_store,
        users=SQLUsersRepository(factory=connection_factory),
    )
    return users_service


@pytest.fixture()
def admin_user_id() -> str:
    return "ZLP35KRt4jm8EkaebeWjJP"


@pytest.fixture()
def normal_user_id() -> str:
    return "UAF65EbeDYf7X8CfjZfoqM"
