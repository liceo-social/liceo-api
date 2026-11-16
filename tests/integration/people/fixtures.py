from dataclasses import dataclass

from liceo.people.domain import vo


@dataclass
class ProjectFixture:
    id: str
    created_by: str
