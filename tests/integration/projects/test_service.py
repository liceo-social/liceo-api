from liceo.projects.application import dtos, service


def get_create_project_dto(created_by: str) -> dtos.CreateProjectDTO:
    return dtos.CreateProjectDTO(
        name="New Project",
        description="This project is meant to help people",
        created_by=created_by,
    )


def test_create_project_successfully(
    admin_user_id: str, project_service: service.ProjectService
):
    saved = project_service.create_project(get_create_project_dto(admin_user_id))

    assert len(saved._events) == 2
    assert len(saved.coordinators) == 1
    assert saved.owner
    assert saved.id.id
