from typing import Annotated

from fastapi import Body, Depends, Path, Query

from liceo.infra.adapters.di import (
    ConnectionFactoryDependency,
    ConnectionManagerDependency,
    EventStoreDependency,
    TransactionManagerDependency,
)
from liceo.mail.adapters.di import (
    MailSchedulerServiceDependency,
    TemplateRenderDependency,
)
from liceo.security.common.adapters.di import SecurityServiceDependency, UserInfo

from ..application.repository import (
    UsersImagesRepository,
    UsersOneTimeTokensRepository,
    UsersRepository,
)
from ..application.service import UserNotificationService
from .repositories import (
    SQLUsersImagesRepository,
    SQLUsersOneTimeTokensRepository,
    SQLUsersRepository,
)
from .requests import (
    CreateUserRequest,
    FilteringUsersRequest,
    ResetPasswordConfirmationRequest,
    ResetPasswordRequest,
    ShowUserRequest,
    UpdatePasswordFields,
    UpdatePasswordRequest,
    UpdateSecurityFields,
    UpdateSecurityRequest,
    UpdateUserDetails,
    UpdateUserRequest,
    UserDetails,
    ShowProfileRequest,
)
from .service import DatabaseBackedUserNotificationsService, UsersService

# ----- NOTIFICATIONS


def create_user_notifications(
    mails: MailSchedulerServiceDependency,
    templates: TemplateRenderDependency,
    connection_manager: ConnectionManagerDependency,
    transaction_manager: TransactionManagerDependency,
):
    return DatabaseBackedUserNotificationsService(
        mails=mails,
        templates=templates,
        connection_manager_factory=connection_manager,
        transaction_manager_factory=transaction_manager,
    )


NotificationsDependency = Annotated[
    UserNotificationService, Depends(create_user_notifications)
]


# ----- REPOSITORIES
def repository(connection_factory: ConnectionFactoryDependency) -> UsersRepository:
    return SQLUsersRepository(factory=connection_factory)


RepositoryDependency = Annotated[UsersRepository, Depends(repository)]


def images_repository(
    connection_factory: ConnectionFactoryDependency,
) -> UsersImagesRepository:
    return SQLUsersImagesRepository(factory=connection_factory)


ImagesRepositoryDependency = Annotated[
    UsersImagesRepository, Depends(images_repository)
]


def tokens_repository(
    connection_factory: ConnectionFactoryDependency,
) -> UsersOneTimeTokensRepository:
    return SQLUsersOneTimeTokensRepository(factory=connection_factory)


TokensRepositoryDependency = Annotated[
    UsersOneTimeTokensRepository, Depends(tokens_repository)
]


# ---- SERVICES
def users_service(
    repository: RepositoryDependency,
    images_repository: ImagesRepositoryDependency,
    event_store: EventStoreDependency,
    security: SecurityServiceDependency,
    transaction_manager: TransactionManagerDependency,
    connection_manager: ConnectionManagerDependency,
    tokens_repository: TokensRepositoryDependency,
    notifications: NotificationsDependency,
) -> UsersService:
    return UsersService(
        users=repository,
        images=images_repository,
        security=security,
        event_store=event_store,
        connection_manager_factory=connection_manager,
        transaction_manager_factory=transaction_manager,
        tokens=tokens_repository,
        notifications=notifications,
    )


UsersServiceDependency = Annotated[UsersService, Depends(users_service)]

# ------ REQUESTS

FilteringUsersRequestDependency = Annotated[FilteringUsersRequest, Query()]


def get_create_user_request(user: UserInfo, fields: UserDetails = Body()):
    return CreateUserRequest(fields=fields, created_by=user)


CreateUserRequestDependency = Annotated[
    CreateUserRequest, Depends(get_create_user_request)
]


def get_update_user_request(
    user: UserInfo, id: str = Path(), fields: UpdateUserDetails = Body()
):
    return UpdateUserRequest(id=id, fields=fields, updated_by=user)


UpdateUserRequestDependency = Annotated[
    UpdateUserRequest, Depends(get_update_user_request)
]


def get_update_password_request(
    user: UserInfo, id: str = Path(), fields: UpdatePasswordFields = Body()
):
    return UpdatePasswordRequest(id=id, fields=fields, updated_by=user)


UpdatePasswordRequestDependency = Annotated[
    UpdatePasswordRequest, Depends(get_update_password_request)
]


def get_update_security_request(
    user: UserInfo, id: str = Path(), fields: UpdateSecurityFields = Body()
):
    return UpdateSecurityRequest(id=id, updated_by=user, fields=fields)


UpdateSecurityRequestDependency = Annotated[
    UpdateSecurityRequest, Depends(get_update_security_request)
]


def get_show_user_request(id: str = Path()):
    return ShowUserRequest(id=id)


ShowUserRequestDependency = Annotated[ShowUserRequest, Depends(get_show_user_request)]


ResetPasswordRequestDependency = Annotated[
    ResetPasswordRequest, Depends(ResetPasswordRequest)
]


ResetPasswordConfirmationRequestDependency = Annotated[
    ResetPasswordConfirmationRequest, Body()
]


def create_show_request_dependency(user_info: UserInfo):
    return ShowProfileRequest(id=user_info.id)


ShowProfileRequestDependency = Annotated[
    ShowProfileRequest, Depends(create_show_request_dependency)
]
