from dataclasses import dataclass


@dataclass
class I18Error(Exception):
    code: str
    message: str
    http: int | None = None


# HTTP (400)
@dataclass
class ValidationError(I18Error):
    def __init__(self, field: str = "unknown"):
        return super().__init__("VALIDATION", field)


# HTTP (404)
class NotFoundError(I18Error):
    def __init__(self, entity_name: str, id: str = "unknown"):
        return super().__init__(
            "NOT-FOUND",
            "{} ({}) not found".format(entity_name, id),
        )


# HTTP (403)
@dataclass
class NotAuthorizedError(I18Error):
    def __init__(self, message: str = "not allowed"):
        return super().__init__("FORBIDDEN", message, 403)


# HTTP (409)
@dataclass
class AlreadyExistsError(I18Error):
    def __init__(self, message: str = "unknown"):
        return super().__init__("UNIQUE", message, 409)


@dataclass
class NotImplementedError(I18Error):
    def __init__(self):
        return super().__init__("not_implemented", "functionality not implemented")
