from dataclasses import dataclass

from liceo.infra.domain.error import NotFoundError

from .entities import Person


class PersonNotFound(NotFoundError):
    def __init__(self):
        super().__init__(entity_name=Person.__name__)
