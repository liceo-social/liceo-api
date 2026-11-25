from liceo.projects.application import dtos, service
from liceo.projects.domain.vo import MemberType

from .conftest import CreatedPersonFixture


def get_create_project_input(
    created_by: str, name: str = "New Project"
) -> service.CreateProjectInput:
    return service.CreateProjectInput(
        name=name,
        description="This project is meant to help people",
        created_by=created_by,
    )


def test_create_project_successfully(
    admin_user_id: str, project_service: service.ProjectService
):
    saved = project_service.create_project(get_create_project_input(admin_user_id))

    assert len(saved._events) == 2
    assert len(saved.coordinators) == 1
    assert saved.owner
    assert saved.id.id


def test_add_coordinator_to_project(
    admin_user_id: str, normal_user_id: str, project_service: service.ProjectService
):
    saved = project_service.create_project(get_create_project_input(admin_user_id))
    assert len(saved.coordinators) == 1

    added_coordinators = project_service.add_multiple_coordinators(
        service.AddMultipleCoordinatorsInput(
            user_ids=[normal_user_id],
            project_id=saved.id.id,
            is_owner=False,
            added_by=admin_user_id,
        )
    )
    assert len(added_coordinators) == 1
    assert not added_coordinators[0].is_owner

    from_db = project_service.find_all_coordinators_by_project_ids(
        service.FindAllProjectCoordinatorsInput(project_ids=[saved.id.id])
    )
    assert from_db.total == 2


def test_add_cycle_to_project(
    admin_user_id: str,
    project_service: service.ProjectService,
):
    new_project = project_service.create_project(
        get_create_project_input(admin_user_id)
    )
    new_cycle_id = project_service.add_cycle(
        service.AddProjectCycleInput(
            name="cycle-2026/2027", project_id=new_project.id.id, added_by=admin_user_id
        )
    )

    assert new_cycle_id.id

    loaded = project_service.load_cycle(new_cycle_id)

    assert not loaded.is_active
    assert loaded.active_since is None


def test_add_multiple_members_of_type_person_to_project(
    admin_user_id: str,
    created_person_fixture: CreatedPersonFixture,
    project_service: service.ProjectService,
):
    new_project = project_service.create_project(
        get_create_project_input(admin_user_id)
    )
    new_cycle_id = project_service.add_cycle(
        service.AddProjectCycleInput(
            name="cycle-2026/2027",
            project_id=new_project.id.id,
            added_by=admin_user_id,
            is_active=True,
        )
    )
    members_added = project_service.add_members(
        service.AddMembersInput(
            project_id=new_project.id.id,
            cycle_id=new_cycle_id.id,
            members=[service.MemberInput(created_person_fixture.id, MemberType.PERSON)],
            created_by=admin_user_id,
        )
    )

    assert len(members_added) == 1


def test_add_member_to_multiple_projects(
    admin_user_id: str,
    created_person_fixture: CreatedPersonFixture,
    project_service: service.ProjectService,
):
    new_project = project_service.create_project(
        get_create_project_input(admin_user_id)
    )
    project_service.add_cycle(
        service.AddProjectCycleInput(
            name="cycle-2026/2027",
            project_id=new_project.id.id,
            added_by=admin_user_id,
            is_active=True,
        )
    )
    member_projects = project_service.add_person_to_projects(
        service.AddPersonToProjectsInput(
            project_ids=[new_project.id.id],
            person_id=created_person_fixture.id,
            created_by=admin_user_id,
        )
    )

    assert len(member_projects) == 1


def test_filter_projects_by_name(
    admin_user_id: str, project_service: service.ProjectService
):
    project_a = project_service.create_project(
        get_create_project_input(created_by=admin_user_id, name="project_a")
    )
    project_b = project_service.create_project(
        get_create_project_input(created_by=admin_user_id, name="project_b")
    )

    result_a = project_service.filter_projects(
        service.FilterProjectsInput(name="project_a")
    )

    assert result_a.total == 1
    assert result_a.data[0].name == project_a.name

    result_b = project_service.filter_projects(
        service.FilterProjectsInput(name="project_b")
    )

    assert result_b.total == 1
    assert result_b.data[0].name == project_b.name

    result_c = project_service.filter_projects(service.FilterProjectsInput())

    assert result_c.total == 2


def test_find_coordinators_by_project_ids(
    admin_user_id: str, normal_user_id: str, project_service: service.ProjectService
):
    project = project_service.create_project(
        get_create_project_input(created_by=admin_user_id, name="project_a")
    )

    assert len(project.coordinators) == 1

    project_service.add_multiple_coordinators(
        service.AddMultipleCoordinatorsInput(
            user_ids=[normal_user_id],
            project_id=project.id.id,
            is_owner=False,
            added_by=admin_user_id,
        )
    )

    reloaded = project_service.load(project.id)

    assert len(reloaded.coordinators) == 2


def test_remove_members_from_project(
    admin_user_id: str,
    project_service: service.ProjectService,
    created_person_fixture: CreatedPersonFixture,
):
    new_project = project_service.create_project(
        get_create_project_input(admin_user_id)
    )
    new_cycle_id = project_service.add_cycle(
        service.AddProjectCycleInput(
            name="cycle-2026/2027",
            project_id=new_project.id.id,
            added_by=admin_user_id,
            is_active=True,
        )
    )
    member_projects = project_service.add_person_to_projects(
        service.AddPersonToProjectsInput(
            project_ids=[new_project.id.id],
            person_id=created_person_fixture.id,
            created_by=admin_user_id,
        )
    )

    assert len(member_projects) == 1

    removed_members = project_service.remove_members(
        service.RemoveMembersFromProjectInput(
            project_id=new_project.id.id,
            cycle_id=new_cycle_id.id,
            ids=[
                service.MemberId(created_person_fixture.id, service.MemberIdType.PERSON)
            ],
            removed_by=admin_user_id,
        )
    )

    assert len(removed_members) == 1
    assert removed_members[0].id.id == created_person_fixture.id

    # default_cycle  = project_service.load_default_cycle(new_project.id)
    # assert len(default_cycle.member_count) == 0


def test_remove_coordinators_from_project(
    admin_user_id: str, normal_user_id: str, project_service: service.ProjectService
):
    saved = project_service.create_project(get_create_project_input(admin_user_id))
    assert len(saved.coordinators) == 1
    assert saved._version == 2

    added_coordinators = project_service.add_multiple_coordinators(
        service.AddMultipleCoordinatorsInput(
            user_ids=[normal_user_id],
            project_id=saved.id.id,
            is_owner=False,
            added_by=admin_user_id,
        )
    )

    reloaded = project_service.load(project_id=saved.id)

    assert reloaded._version == 3
    assert len(added_coordinators) == 1
    assert not added_coordinators[0].is_owner

    from_db = project_service.find_all_coordinators_by_project_ids(
        service.FindAllProjectCoordinatorsInput(project_ids=[saved.id.id])
    )

    assert from_db.total == 2

    removed_coordinators = project_service.remove_coordinators_from_project(
        dtos.RemoveCoordinatorsFromProjectDTO(
            project_id=saved.id.id,
            coordinator_ids=[normal_user_id],
            removed_by=admin_user_id,
        )
    )

    assert len(removed_coordinators) == 1

    reloaded = project_service.load(project_id=saved.id)

    assert reloaded._version == 4
    assert len(reloaded.coordinators) == 1
