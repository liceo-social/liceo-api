from liceo.infra.domain.error import (
    NotAuthorizedError,
    NotFoundError,
    AlreadyExistsError,
)


class ProjectNotFoundError(NotFoundError):
    def __init__(self):
        return super().__init__(entity_name="Project")


class ProjectAlreadyExists(AlreadyExistsError):
    def __init__(self):
        return super().__init__("project is already present")


class CycleNotFoundError(NotFoundError):
    def __init__(self):
        return super().__init__(entity_name="Cycle")


class UserIsNotACoordinator(NotAuthorizedError):
    def __init__(self):
        return super().__init__(
            message="this action should be done by a project coordinator"
        )


class CantRemoveTheOnlyRemainingCoordinator(NotAuthorizedError):
    def __init__(self):
        return super().__init__(
            message="can't remove the last remaining coordinator in project"
        )
