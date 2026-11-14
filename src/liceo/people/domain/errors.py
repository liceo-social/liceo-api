from dataclasses import dataclass

from liceo.infra.domain.error import I18Error


class PersonNotFound(I18Error):
    def __init__(self):
        super().__init__(
            "security.people.error.person_not_found",
            "person not found",
        )


@dataclass
class BasicDetailsError(Exception):
    field: str


class NoProjectsAttached(Exception):
    pass


class NoResponsible(Exception):
    pass


class ResponsibleNotFromProjects(Exception):
    pass


class NoEmergencyContact(Exception):
    pass
