import pytest

from liceo.security.users.application.dtos import (
    CreateUserDTO,
    CurrentUserDTO
)
from liceo.security.users.application.service import AbstractUsersService
from liceo.security.users.domain.errors import UserIsAlreadyPresent
from liceo.security.users.domain.vo import UserId


def test_create_user_successfully(
    admin_user_id: str, users_service: AbstractUsersService
):
    admin_user = users_service.get_user(UserId(admin_user_id))

    assert admin_user

    new_user = users_service.create_user(
        CreateUserDTO(
            name="Peter",
            surname="Doe",
            photo=None,
            role="ROLE_USER",
            username="peter.doe@liceo.social",
            created_by=CurrentUserDTO(
                id=admin_user.id, is_admin=True, roles=admin_user.roles
            ),
        )
    )

    assert new_user
    assert new_user.id.id
    assert "ROLE_USER" in new_user.roles


def test_create_user_fails_because_same_username(
    admin_user_id: str, users_service: AbstractUsersService
):
    with pytest.raises(UserIsAlreadyPresent):
        admin_user = users_service.get_user(UserId(admin_user_id))
        same_data = CreateUserDTO(
            name="Peter",
            surname="Doe",
            photo=None,
            role="ROLE_USER",
            username="peter.doe@liceo.social",
            created_by=CurrentUserDTO(
                id=admin_user.id, is_admin=True, roles=admin_user.roles
            ),
        )

        # first time it should work
        assert users_service.create_user(same_data)
        # second time should fail using same data
        users_service.create_user(same_data)
