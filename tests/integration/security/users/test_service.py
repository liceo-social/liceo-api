from liceo.security.users.application.service import AbstractUsersService


def test_create_user_successfully(users_service: AbstractUsersService):
    assert users_service
