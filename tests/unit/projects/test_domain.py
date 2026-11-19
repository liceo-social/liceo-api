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


def test_remove_projects_from_project():
    project = entities.Project.create(
        entities.Project.CreateProjectCommand(
            id=vo.ProjectId(id="project-id"),
            name="my project",
            description="description of my project",
            created_by="user-id",
        )
    )

    project = project.add_members(
        entities.Project.AddMultipleMembersCommand(
            project_id=project.id.id,
            people_ids=["person-1", "person-2"],
            created_by="admin-user",
        )
    )

    project = project.remove_members(
        entities.Project.RemoveMembersCommand(
            removed_by=vo.UserId("admin-user"), member_ids=[vo.PersonId("person-1")]
        )
    )

    assert len(project._events) == 4
    assert len(project.members) == 1
    assert project.members[0].person_id == vo.PersonId("person-2")
    assert project.members[0].project_id == project.id
    assert project.members[0].added_by == vo.UserId("admin-user")


def test_remove_coordinators_from_project():
    project = entities.Project.create(
        entities.Project.CreateProjectCommand(
            id=vo.ProjectId(id="project-id"),
            name="my project",
            description="description of my project",
            created_by="user-id",
        )
    )

    assert len(project.coordinators) == 1
    assert project._version == 2

    project = project.add_coordinators(
        entities.Project.AddMultipleCoordinatorsCommand(
            user_ids=["new_coordinator_id"],
            project_id=project.id.id,
            is_owner=False,
            added_by="user-id",
        )
    )

    assert len(project.coordinators) == 2
    assert project._version == 3

    project = project.remove_coordinators(
        entities.Project.RemoveCoordinatorsCommand(
            coordinator_ids=["new_coordinator_id"], removed_by=vo.UserId("user-id")
        )
    )

    assert len(project.coordinators) == 1
    assert project._version == 4


def test_remove_coordinator_fails_because_there_is_only_one():
    with pytest.raises(errors.CantRemoveTheOnlyRemainingCoordinator):
        project = entities.Project.create(
            entities.Project.CreateProjectCommand(
                id=vo.ProjectId(id="project-id"),
                name="my project",
                description="description of my project",
                created_by="user-id",
            )
        )

        project.remove_coordinators(
            entities.Project.RemoveCoordinatorsCommand(
                coordinator_ids=["user_id"], removed_by=vo.UserId("user-id")
            )
        )
