from datetime import datetime
from dataclasses import dataclass
from typing import Callable

from liceo.infra.domain.entities import VersionAwareCommand
from liceo.security.users.domain import vo

@dataclass
class UpdateDetailsCommand(VersionAwareCommand):
    name: str
    photo: str | None
    surname: str
    username: str
    role: str
    changed_by_admin: bool
    changed_by: vo.UserId

@dataclass
class ChangePasswordCommand(VersionAwareCommand):
    old_password: str | None
    new_password: str
    new_password_repeated: str
    changed_by: vo.UserId
    old_password_check_handler: Callable[[str], bool]
    new_password_hashing_handler: Callable[[str], str]

    def is_new_password_repeated_correct(self):
        return self.new_password == self.new_password_repeated


@dataclass
class UpdateSecurityCommand(VersionAwareCommand):
    password_expired: bool
    account_active: bool
    account_blocked: bool
    account_expired: bool
    updated_by: vo.UserId
    updated_by_admin: bool

@dataclass
class CreateUserCommand:
    next_id: Callable[[], str]
    name: str
    photo: str | None
    surname: str
    username: str
    role: str
    created_by: vo.UserId
    created_by_admin: bool

@dataclass
class ResetPasswordRequestCommand:
    hashed_token: str
    created_at: datetime
    expires_at: datetime
    created_by: str


@dataclass
class ResetPasswordCommand:
    hashed_token: str
    password: str
    password_repeated: str
    hashed_password: str