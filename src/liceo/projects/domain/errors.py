from liceo.infra.domain.error import I18Error


class ProjectCreateRequiredFieldError(I18Error):
    def __init__(self, field: str):
        return super().__init__(
            "liceo.projects.error.validation.{}".format(field, id),
            "field ({}) is required".format(field),
        )
