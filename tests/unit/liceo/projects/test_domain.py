import pytest

from liceo.projects.domain import entities, vo, errors


def test_create_project_succeeds():
    project = entities.Project.create(
        entities.Project.CreateProjectCommand(
            id=vo.ProjectId(id="project-id"),
            name="my project",
            description="description of my project",
            created_by="user-id",
        )
    )

    assert project.id.id == "project-id"
    assert project.name == "my project"
    assert project.description == "description of my project"
    assert project.created_by
    assert len(project.coordinators) == 1
    assert project.owner
    assert project.owner.user_id.id == "user-id"
    assert project._version == 2
