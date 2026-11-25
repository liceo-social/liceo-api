from dataclasses import dataclass


@dataclass
class RemoveCoordinatorsFromProjectDTO:
    project_id: str
    coordinator_ids: list[str]
    removed_by: str


@dataclass
class IsCoordinatorInProjectsDTO:
    coordinator_id: str
    project_ids: list[str]
