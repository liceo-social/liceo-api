from datetime import datetime
from dataclasses import dataclass
from liceo.labs.sherlock.domain.entities import Aggregate, AggregateEvent
from typing import Callable, Dict, override
from . import vo, events, commands, errors, constants


@dataclass(init=False)
class User(Aggregate[vo.UserId, vo.UserId]):
    username: str
    password: str
    roles: list[str]
    token: str
    last_authenticated: datetime

    def authenticate(self, cmd: commands.AuthenticationCommand):
        if not cmd.username or len(cmd.username.strip()) < constants.VALIDATION_USERNAME_MIN_LENGTH:
            raise errors.AuthenticationException()

        if not cmd.password or len(cmd.password.strip()) < constants.VALIDATION_PASSWORD_MIN_LENGTH:
            raise errors.AuthenticationException()

        if not cmd.password_matches:
            raise errors.AuthenticationException()

        token = cmd.token_generator(self.id.id, self.roles)

        return self.append(
            events.UserAuthenticated(
                event_by=vo.UserId(cmd.user_id), username=cmd.username, token=token
            )
        )

    def _apply_user_authenticated(self, event: events.UserAuthenticated):
        self.username = event.username
        self.token = event.token
        self.last_authenticated = datetime.now()

    @override
    def get_handlers(self) -> Dict[str, Callable[[AggregateEvent], None]]:
        return {
            constants.USER_AUTHENTICATED: self._apply_user_authenticated
        }

    @property
    def aggregate_type(self) -> str:
        return "USER"
