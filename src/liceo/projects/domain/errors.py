from liceo.infra.domain.error import NotAuthorizedError, NotFoundError

from .entities import Project


class ProjectNoutFoundError(NotFoundError):
    def __init__(self):
        return super().__init__(entity_name=Project.__name__)


class UserIsNotACoordinator(NotAuthorizedError):
    def __init__(self):
        return super().__init__(
            message="this action should be done by a project coordinator"
        )
