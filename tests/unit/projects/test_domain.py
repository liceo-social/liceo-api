from datetime import datetime

import pytest

from liceo.projects.domain import entities, errors, vo


def test_create_project_succeeds():
    project = entities.Project.create(
        entities.Project.CreateProjectCommand(
            id=vo.ProjectId(id="project-id"),
            initial_cycle_id=vo.ProjectCycleId("project-cycle-id"),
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
    assert project._version == 3
    assert project.active_cycle


def test_add_new_cycle():
    project = entities.Project.create(
        entities.Project.CreateProjectCommand(
            id=vo.ProjectId(id="project-id"),
            initial_cycle_id=vo.ProjectCycleId("project_cycle_id"),
            name="my project",
            description="description of my project",
            created_by="user-id",
        )
    )

    project = project.add_project_cycle(
        entities.Project.AddProjectCycleCommand(
            id=vo.ProjectCycleId("cycle-2026-2027"),
            active_from=datetime.now(),
            active_until=datetime.now(),
            created_by=vo.UserId("user-id"),
        )
    )

    assert project._version == 4
    assert project.active_cycle.id.id == "project_cycle_id"


def test_only_one_cycle_can_be_active():
    project = entities.Project.create(
        entities.Project.CreateProjectCommand(
            id=vo.ProjectId(id="project-id"),
            initial_cycle_id=vo.ProjectCycleId("project_cycle_id"),
            name="my project",
            description="description of my project",
            created_by="user-id",
        )
    )

    project = project.add_project_cycle(
        entities.Project.AddProjectCycleCommand(
            id=vo.ProjectCycleId("cycle-2026-2027"),
            name="2027",
            is_active=True,
            active_from=datetime.now(),
            active_until=datetime.now(),
            created_by=vo.UserId("user-id"),
        )
    )

    assert project.cycles[-1].name == "2027"
    assert project.cycles[-1].is_active == True

    project = project.add_project_cycle(
        entities.Project.AddProjectCycleCommand(
            id=vo.ProjectCycleId("another-cycle"),
            name="2028",
            is_active=True,
            active_from=datetime.now(),
            active_until=datetime.now(),
            created_by=vo.UserId("user-id"),
        )
    )

    assert len(project.cycles) == 3
    assert project.cycles[1].name == "2027"
    assert project.cycles[1].is_active == False
    assert project.cycles[2].name == "2028"
    assert project.cycles[2].is_active == True


def test_add_members_to_project_cycle():
    project = entities.Project.create(
        entities.Project.CreateProjectCommand(
            id=vo.ProjectId(id="project-id"),
            initial_cycle_id=vo.ProjectCycleId("project_cycle_id"),
            name="my project",
            description="description of my project",
            created_by="user-id",
        )
    )

    project = project.add_project_cycle(
        entities.Project.AddProjectCycleCommand(
            id=vo.ProjectCycleId("cycle-2026-2027"),
            name="2027",
            is_active=True,
            active_from=datetime.now(),
            active_until=datetime.now(),
            created_by=vo.UserId("user-id"),
        )
    )

    project = project.add_members(
        entities.Project.AddMultipleMembersCommand(
            cycle_id="cycle-2026-2027",
            ids=[
                vo.ProjectCycleMemberId(
                    "user-1", vo.ProjectCycleId("cycle-2026-2027"), vo.MemberType.USER
                ),
                vo.ProjectCycleMemberId(
                    "person-1",
                    vo.ProjectCycleId("cycle-2026-2027"),
                    vo.MemberType.PERSON,
                ),
            ],
            created_by="user-id",
        )
    )

    project = project.add_project_cycle(
        entities.Project.AddProjectCycleCommand(
            id=vo.ProjectCycleId("cycle-2028-2029"),
            name="2028",
            is_active=False,
            active_from=datetime.now(),
            active_until=datetime.now(),
            created_by=vo.UserId("user-id"),
        )
    )

    project = project.add_members(
        entities.Project.AddMultipleMembersCommand(
            cycle_id="cycle-2028-2029",
            ids=[
                vo.ProjectCycleMemberId(
                    "user-1", vo.ProjectCycleId("cycle-2028-2029"), vo.MemberType.USER
                ),
            ],
            created_by="user-id",
        )
    )

    assert len(project.cycles) == 3
    assert len(project.cycles[1].members) == 2
    assert len(project.cycles[2].members) == 1


def test_remove_members_from_project_cycle():
    project = entities.Project.create(
        entities.Project.CreateProjectCommand(
            id=vo.ProjectId(id="project-id"),
            initial_cycle_id=vo.ProjectCycleId("project_cycle_id"),
            name="my project",
            description="description of my project",
            created_by="user-id",
        )
    )

    project = project.add_project_cycle(
        entities.Project.AddProjectCycleCommand(
            id=vo.ProjectCycleId("cycle-2026-2027"),
            name="2027",
            is_active=True,
            active_from=datetime.now(),
            active_until=datetime.now(),
            created_by=vo.UserId("user-id"),
        )
    )

    assert project.active_cycle

    cycle_id = project.active_cycle.id
    project = project.add_members(
        entities.Project.AddMultipleMembersCommand(
            cycle_id="cycle-2026-2027",
            ids=[
                vo.ProjectCycleMemberId("user-1", cycle_id, vo.MemberType.USER),
                vo.ProjectCycleMemberId("person-1", cycle_id, vo.MemberType.PERSON),
            ],
            created_by="user-id",
        )
    )

    project = project.remove_members(
        entities.Project.RemoveMembersCommand(
            cycle_id=vo.ProjectCycleId("cycle-2026-2027"),
            ids=[
                vo.ProjectCycleMemberId(
                    "person-1",
                    vo.ProjectCycleId("cycle-2026-2027"),
                    vo.MemberType.PERSON,
                )
            ],
            removed_by=vo.UserId("user-id"),
        )
    )

    assert len(project._events) == 6
    assert len(project.cycles) == 2
    assert len(project.cycles[1].members) == 1


def test_remove_coordinators_from_project():
    project = entities.Project.create(
        entities.Project.CreateProjectCommand(
            id=vo.ProjectId(id="project-id"),
            initial_cycle_id=vo.ProjectCycleId("project_cycle_id"),
            name="my project",
            description="description of my project",
            created_by="user-id",
        )
    )

    assert len(project.coordinators) == 1
    assert project._version == 3

    project = project.add_coordinators(
        entities.Project.AddMultipleCoordinatorsCommand(
            user_ids=["new_coordinator_id"],
            project_id=project.id.id,
            is_owner=False,
            added_by="user-id",
        )
    )

    assert len(project.coordinators) == 2
    assert project._version == 4

    project = project.remove_coordinators(
        entities.Project.RemoveCoordinatorsCommand(
            coordinator_ids=["new_coordinator_id"], removed_by=vo.UserId("user-id")
        )
    )

    assert len(project.coordinators) == 1
    assert project._version == 5


def test_remove_coordinator_fails_because_there_is_only_one():
    with pytest.raises(errors.CantRemoveTheOnlyRemainingCoordinator):
        project = entities.Project.create(
            entities.Project.CreateProjectCommand(
                id=vo.ProjectId(id="project-id"),
                initial_cycle_id=vo.ProjectCycleId("project_cycle_id"),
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
