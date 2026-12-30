import pytest

from liceo.security.authentication.domain.entities import User
from liceo.security.authentication.domain import vo, commands, errors

TOKEN = "token"


def create_user():
    user = User(id=vo.UserId(id="user-id"))
    user.username = "user@liceo.social"
    user.roles = ["ROLE_ADMIN"]
    return user


def TOKEN_GENERATOR(username: str, roles: list[str]):
    return TOKEN


def test_should_authenticate_successfully_with_proper_credentials():
    command = commands.AuthenticationCommand(
        username="username@domain.com",
        password="password",
        password_matches=True,
        token_generator=TOKEN_GENERATOR,
        user_id="user_id",
    )

    authenticated_user = create_user().authenticate(command)
    assert authenticated_user.token == TOKEN
    assert len(authenticated_user._events) == 1


def test_should_fail_when_missing_credentials():
    command = commands.AuthenticationCommand(
        user_id="user_id",
        username="",
        password="",
        password_matches=True,
        token_generator=TOKEN_GENERATOR,
    )

    with pytest.raises(errors.AuthenticationException):
        create_user().authenticate(command)


def test_should_fail_when_credentials_are_empty():
    command = commands.AuthenticationCommand(
        user_id="user_id",
        username="",
        password="",
        password_matches=True,
        token_generator=TOKEN_GENERATOR,
    )

    with pytest.raises(errors.AuthenticationException):
        create_user().authenticate(command)


def test_should_fail_when_username_is_not_long_enough():
    command = commands.AuthenticationCommand(
        user_id="user_id",
        username="some",
        password="password",
        password_matches=True,
        token_generator=TOKEN_GENERATOR,
    )

    with pytest.raises(errors.AuthenticationException):
        create_user().authenticate(command)


def test_should_fail_when_password_is_not_long_enough():
    command = commands.AuthenticationCommand(
        user_id="user_id",
        username="some",
        password="pass",
        password_matches=True,
        token_generator=TOKEN_GENERATOR,
    )

    with pytest.raises(errors.AuthenticationException):
        create_user().authenticate(command)
