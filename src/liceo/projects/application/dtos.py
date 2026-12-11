from dataclasses import dataclass, field

from liceo.infra.domain.vo import Pagination


@dataclass
class FilterProjectsDTO:
    name: str | None = field(default=None)
    pagination: Pagination = field(default_factory=Pagination)
