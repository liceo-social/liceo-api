from datetime import datetime
from dataclasses import dataclass
from liceo.labs.sherlock.domain.entities import AggregateEvent

from ..domain import constants

@dataclass(kw_only=True)
class UserAuthenticated(AggregateEvent):
    event_type: str = constants.USER_AUTHENTICATED
    username: str
    token: str