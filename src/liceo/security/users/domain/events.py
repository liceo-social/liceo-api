from datetime import datetime
from dataclasses import dataclass
from liceo.labs.sherlock.domain.entities import AggregateEvent, Sensitive
from liceo.security.users.domain import vo, constants

@dataclass(kw_only=True)
class DetailsChanged(AggregateEvent):
    event_type: str = constants.USER_BASIC_DETAILS_CHANGED
    name: str
    photo: str | None
    surname: str
    username: str
    role: str
    changed_by: vo.UserId



@dataclass(kw_only=True)
class PasswordChanged(AggregateEvent):
    event_type: str = constants.USER_PASSWORD_CHANGED
    changed_by: vo.UserId
    new_password: Sensitive[str]


@dataclass(kw_only=True)
class SecurityUpdated(AggregateEvent):
    event_type: str = constants.USER_SECURITY_UPDATED
    password_expired: bool
    account_active: bool
    account_blocked: bool
    account_expired: bool
    updated_by: vo.UserId



@dataclass(kw_only=True)
class UserCreated(AggregateEvent):
    event_type: str = constants.USER_CREATED
    name: str
    surname: str
    photo: str | None
    username: str
    role: str
    created_by: vo.UserId



@dataclass(kw_only=True)
class ResetPasswordRequestCreated(AggregateEvent):
    event_type: str = constants.RESET_PASSWORD_REQUEST_CREATED
    hashed_token: str
    created_at: datetime
    expires_at: datetime



@dataclass(kw_only=True)
class PasswordReset(AggregateEvent):
    event_type: str = constants.PASSWORD_RESET
    password: str