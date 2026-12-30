from datetime import datetime
from dataclasses import dataclass, field
from typing import Callable, override, Dict

from liceo.infra.domain.entities import AuditableAggregate
from liceo.labs.sherlock.domain.entities import AggregateEvent, Sensitive
from liceo.security.users.domain import vo, commands, events, errors, constants


@dataclass(init=False)
class User(AuditableAggregate[vo.UserId, vo.UserId]):
    # details
    name: str = field()
    surname: str = field()
    username: str = field()
    photo: str | None = field(default=None)
    active: bool = field(default=False)
    roles: list[str] = field(default_factory=list)
    # changed individually
    password: str | None = field(default=None)
    password_expired: bool = field(default=False)
    account_active: bool = field(default=False)
    account_blocked: bool = field(default=False)
    account_expired: bool = field(default=False)
    # reset password token
    reset_password_token: vo.ResetPassworToken | None

    @staticmethod
    def create(cmd: commands.CreateUserCommand):
        if not cmd.created_by_admin:
            raise errors.AttemptedByNoAdmin()

        return User(id=vo.UserId(id=cmd.next_id())).append(
            events.UserCreated(
                event_by=cmd.created_by,
                created_by=cmd.created_by,
                name=cmd.name,
                photo=cmd.photo,
                surname=cmd.surname,
                username=cmd.username,
                role=cmd.role,
            )
        )

    def _apply_user_created(self, event: events.UserCreated):
        self.mark_created_by(event.created_by)
        self.name = event.name
        self.photo = event.photo
        self.surname = event.surname
        self.username = event.username
        self.roles = [event.role]

    def _is_changed_by_same_user(self, changed_by: vo.UserId):
        return self.id and self.id == changed_by

    def update_details(self, cmd: commands.UpdateDetailsCommand):
        if not self.check_version_matches(cmd.expected_version):
            raise errors.EditedByOtherUser()

        if not (self._is_changed_by_same_user(cmd.changed_by) or cmd.changed_by_admin):
            raise errors.NotChangedBySameUserError()

        return self.append(
            events.DetailsChanged(
                event_by=cmd.changed_by,
                changed_by=cmd.changed_by,
                name=cmd.name,
                surname=cmd.surname,
                username=cmd.username,
                photo=cmd.photo,
                role=cmd.role,
            )
        )

    def _apply_details_changed(self, event: events.DetailsChanged):
        self.mark_updated_by(event.changed_by)
        self.photo = event.photo
        self.name = event.name
        self.surname = event.surname
        self.username = event.username
        self.roles = [event.role]

    def change_password(self, cmd: commands.ChangePasswordCommand):
        if not self.check_version_matches(cmd.expected_version):
            raise errors.EditedByOtherUser()

        if not self._is_changed_by_same_user(cmd.changed_by):
            raise errors.NotChangedBySameUserError()

        if not cmd.is_new_password_repeated_correct():
            raise errors.RepeatedPasswordNotCorrect()

        if cmd.old_password is None or not cmd.old_password_check_handler(
            cmd.old_password
        ):
            raise errors.OldPasswordNotCorrect()

        return self.append(
            events.PasswordChanged(
                event_by=cmd.changed_by,
                changed_by=cmd.changed_by,
                new_password=Sensitive(
                    cmd.new_password_hashing_handler(cmd.new_password)
                ),
            )
        )

    def _apply_password_changed(self, event: events.PasswordChanged):
        self.password = event.new_password.value
        self.mark_updated_by(event.changed_by)

    def update_security(self, cmd: commands.UpdateSecurityCommand):
        if not self.check_version_matches(cmd.expected_version):
            raise errors.EditedByOtherUser()

        if not cmd.updated_by_admin:
            raise errors.AttemptedByNoAdmin()

        return self.append(
            events.SecurityUpdated(
                event_by=cmd.updated_by,
                updated_by=cmd.updated_by,
                account_active=cmd.account_active,
                account_blocked=cmd.account_blocked,
                account_expired=cmd.account_expired,
                password_expired=cmd.password_expired,
            )
        )

    def _apply_security_update(self, event: events.SecurityUpdated):
        self.password_expired = event.password_expired
        self.account_active = event.account_active
        self.account_blocked = event.account_blocked
        self.account_expired = event.account_expired
        self.mark_updated_by(self.updated_by)

    def reset_password_request(self, cmd: commands.ResetPasswordRequestCommand):
        return self.append(
            events.ResetPasswordRequestCreated(
                hashed_token=cmd.hashed_token,
                created_at=cmd.created_at,
                expires_at=cmd.expires_at,
                event_by=vo.UserId(cmd.created_by),
            )
        )

    def _apply_reset_password_request_created(self, event: events.ResetPasswordRequestCreated):
        self.reset_password_token = vo.ResetPassworToken(
            hashed_token=event.hashed_token,
            created_at=event.created_at,
            expires_at=event.expires_at,
            used_at=None,
        )

    def reset_password(self, cmd: commands.ResetPasswordCommand):
        if not (cmd.password and cmd.password_repeated):
            raise errors.MissingResetPasswordValues()

        if cmd.password != cmd.password_repeated:
            raise errors.RepeatedPasswordNotCorrect()

        return self.append(
            events.PasswordReset(password=cmd.hashed_password, event_by=self.id)
        )

    def _apply_password_reset(self, event: events.PasswordReset):
        if self.reset_password_token:
            self.reset_password_token.used_at = datetime.now()
            self.password = event.password

    @override
    def get_handlers(self) -> Dict[str, Callable[[AggregateEvent], None]]:
        return {
            constants.USER_CREATED: self._apply_user_created,
            constants.USER_BASIC_DETAILS_CHANGED: self._apply_details_changed,
            constants.USER_PASSWORD_CHANGED: self._apply_password_changed,
            constants.USER_SECURITY_UPDATED: self._apply_security_update,
            constants.RESET_PASSWORD_REQUEST_CREATED: self._apply_reset_password_request_created,
            constants.PASSWORD_RESET: self._apply_password_reset
        }

    @property
    def full_name(self):
        return f"{self.name} {self.surname}"

    @property
    def aggregate_type(self) -> str:
        return "USER"
