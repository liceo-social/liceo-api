from liceo.infra.domain.error import I18Error


class ProjectRequiredFieldError(I18Error):
    def __init__(self, field: str):
        return super().__init__(
            "liceo.projects.error.validation.{}".format(field, id),
            "field ({}) is required".format(field),
        )


class MissingRemovedBy(ProjectRequiredFieldError):
    def __init__(self):
        super().__init__("removed_by")
