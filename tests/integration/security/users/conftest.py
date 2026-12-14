import pytest
from jinja2 import Environment, PackageLoader, select_autoescape

from liceo.infra.domain.vo import LiceoConfiguration
from liceo.labs.db.core import (
    ConnectionFactory,
    ConnectionManagerFactory,
    TransactionManagerFactory,
)
from liceo.labs.sherlock.application.service import EventStoreService
from liceo.mail.adapters.repository import SQLMailRepository
from liceo.mail.adapters.service import (
    DatabaseMailSchedulerService,
    Jinja2RendererService,
)
from liceo.mail.application.repository import MailRepository
from liceo.mail.application.service import MailScheduler, TemplateRenderer
from liceo.security.common.adapters.service import DatabaseAwareSecurityService
from liceo.security.common.application.service import SecurityService
from liceo.security.permissions.application.repository import PermissionsRepository
from liceo.security.users.adapters.repositories import (
    SQLUsersImagesRepository,
    SQLUsersOneTimeTokensRepository,
    SQLUsersRepository,
)
from liceo.security.users.adapters.service import (
    DatabaseBackedUserNotificationsService,
    UsersService,
)
from liceo.security.users.application import repository, service


@pytest.fixture(scope="module")
def user_repository(
    connection_factory: ConnectionFactory,
) -> repository.UsersRepository:
    return SQLUsersRepository(connection_factory)


@pytest.fixture(scope="module")
def mail_repository(connection_factory: ConnectionFactory):
    return SQLMailRepository(factory=connection_factory)


@pytest.fixture(scope="module")
def mail_scheduler_service(
    connection_manager: ConnectionManagerFactory,
    transaction_manager: TransactionManagerFactory,
    mail_repository: MailRepository,
    event_store: EventStoreService,
):
    return DatabaseMailSchedulerService(
        connection_manager_factory=connection_manager,
        transaction_manager_factory=transaction_manager,
        repository=mail_repository,
        event_store=event_store,
    )


@pytest.fixture(scope="module")
def mail_template_render() -> TemplateRenderer:
    return Jinja2RendererService(
        environment=Environment(
            loader=PackageLoader("liceo.mail.adapters"), autoescape=select_autoescape()
        )
    )


@pytest.fixture(scope="module")
def notifications(
    connection_manager_factory: ConnectionManagerFactory,
    transaction_manager_factory: TransactionManagerFactory,
    mail_template_render: TemplateRenderer,
    mail_scheduler_service: MailScheduler,
) -> service.UserNotificationService:
    return DatabaseBackedUserNotificationsService(
        connection_manager_factory=connection_manager_factory,
        transaction_manager_factory=transaction_manager_factory,
        mails=mail_scheduler_service,
        templates=mail_template_render,
    )


@pytest.fixture(scope="module")
def images_repository(
    connection_factory: ConnectionFactory,
) -> repository.UsersImagesRepository:
    return SQLUsersImagesRepository(factory=connection_factory)


@pytest.fixture(scope="module")
def tokens(
    connection_factory: ConnectionFactory,
) -> repository.UsersOneTimeTokensRepository:
    return SQLUsersOneTimeTokensRepository(factory=connection_factory)


@pytest.fixture(scope="module")
def security_service(
    repository: PermissionsRepository,
    config: LiceoConfiguration,
    connection_manager_factory: ConnectionManagerFactory,
) -> SecurityService:
    return DatabaseAwareSecurityService(
        config=config,
        repository=repository,
        connection_manager_factory=connection_manager_factory,
    )


@pytest.fixture(scope="module")
def user_service(
    users: repository.UsersRepository,
    connection_manager_factory: ConnectionManagerFactory,
    transaction_manager_factory: TransactionManagerFactory,
    event_store: EventStoreService,
    security_service: SecurityService,
    notifications: service.UserNotificationService,
    tokens: repository.UsersOneTimeTokensRepository,
    images: repository.UsersImagesRepository,
) -> service.AbstractUsersService:
    return UsersService(
        connection_manager_factory=connection_manager_factory,
        transaction_manager_factory=transaction_manager_factory,
        users=users,
        tokens=tokens,
        images=images,
        security=security_service,
        event_store=event_store,
        notifications=notifications,
    )
