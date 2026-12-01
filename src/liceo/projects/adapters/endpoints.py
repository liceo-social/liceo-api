from liceo.infra.adapters.rest.endpoints import RestGroupSpec, open_api_permissions
from liceo.security.common.adapters.di import has_permission

from ..adapters import di, permissions, responses
from ..domain import errors

specs = RestGroupSpec(
    name="PROJECTS",
    path="/projects",
    description="Operations for managing projects",
)

router = specs.create_router()


@router.get(
    path="/",
    summary="Lists projects and could filter by name",
    dependencies=[has_permission(permissions.PROJECTS_LIST)],
    openapi_extra={**open_api_permissions([permissions.PROJECTS_LIST])},
)
def list(
    request: di.ListProjectsRequestDependency, service: di.ProjectServiceDependency
) -> responses.ListProjectsResponse:
    return responses.ListProjectsResponse.from_paged(
        service.filter_projects(request.to_input())
    )


@router.post(
    path="/",
    summary="Adds a new project",
    dependencies=[has_permission(permissions.PROJECTS_CREATE)],
    openapi_extra={**open_api_permissions([permissions.PROJECTS_CREATE])},
    responses={
        409: {
            "model": errors.ProjectAlreadyExists,
            "description": "if the project already exists (name is the same)",
        },
    },
)
def create(
    request: di.CreateProjectRequestDependency, service: di.ProjectServiceDependency
) -> responses.ProjectResponse:
    return responses.ProjectResponse.from_project(
        service.create_project(request.to_input())
    )


@router.post(
    path="/{project_id}/coordinators",
    summary="Adds coordinators to the project",
    dependencies=[has_permission(permissions.PROJECTS_ADD_COORDINATOR)],
    openapi_extra={**open_api_permissions([permissions.PROJECTS_ADD_COORDINATOR])},
)
def add_coordinators(
    request: di.AddCoordinatorRequestDependency, service: di.ProjectServiceDependency
) -> responses.ListProjectsCoordinatorsResponse:
    return responses.ListProjectsCoordinatorsResponse.from_list(
        service.add_multiple_coordinators(request.to_input())
    )


@router.post(
    path="/query/coordinators-by-projects",
    summary="Query to get a distinct limited number of coordinators in the projects passed",
    dependencies=[has_permission(permissions.PROJECTS_QUERY_COORDINATORS_BY_PROJECTS)],
    openapi_extra={
        **open_api_permissions([permissions.PROJECTS_QUERY_COORDINATORS_BY_PROJECTS])
    },
)
def list_coordinators(
    request: di.FindAllCoordinatorsByProjectsRequestDependency,
    service: di.ProjectServiceDependency,
) -> responses.ListProjectsCoordinatorsResponse:
    return responses.ListProjectsCoordinatorsResponse.from_paged(
        service.find_all_coordinators_by_project_ids(request.to_input())
    )


@router.delete(
    path="{project_id}/coordinators",
    summary="Deletes coordinators from the project",
    dependencies=[has_permission(permissions.PROJECTS_REMOVE_COORDINATOR)],
    openapi_extra={**open_api_permissions([permissions.PROJECTS_REMOVE_COORDINATOR])},
    responses={
        403: {
            "model": errors.UserIsNotACoordinator,
            "description": "user is not coordinator in the project",
        },
        404: {
            "model": errors.ProjectNotFoundError,
            "description": "If the project is not found",
        },
    },
)
def remove_coordinators(
    request: di.RemoveCoordinatorsRequestDependency,
    service: di.ProjectServiceDependency,
) -> responses.RemoveCoordinatorsResponse:
    return responses.RemoveCoordinatorsResponse.from_list(
        service.remove_coordinators_from_project(request.to_input())
    )


@router.post(
    path="/{project_id}/cycles",
    summary="Adds a project cycle",
    dependencies=[has_permission(permissions.PROJECTS_ADD_CYCLE)],
    openapi_extra={**open_api_permissions([permissions.PROJECTS_ADD_CYCLE])},
)
def add_cycle(
    request: di.AddCycleRequestDependency, service: di.ProjectServiceDependency
) -> responses.AddCycleResponse:
    return responses.AddCycleResponse.from_vo(service.add_cycle(request.to_input()))


@router.post(
    path="/{project_id}/{cycle_id}/members",
    summary="Adds people to a project cycle",
    dependencies=[has_permission(permissions.PROJECTS_ADD_MEMBERSHIP)],
    openapi_extra={**open_api_permissions([permissions.PROJECTS_ADD_MEMBERSHIP])},
)
def add_members(
    request: di.AddMembersToProjectRequestDependency,
    service: di.ProjectServiceDependency,
) -> responses.ListProjectMembersResponse:
    return responses.ListProjectMembersResponse.from_list(
        service.add_members(request.to_input())
    )


@router.delete(
    path="{project_id}/{cycle_id}/members",
    summary="Deletes members from the project cycle",
    dependencies=[has_permission(permissions.PROJECTS_REMOVE_MEMBERSHIP)],
    openapi_extra={**open_api_permissions([permissions.PROJECTS_REMOVE_MEMBERSHIP])},
    responses={
        403: {
            "model": errors.UserIsNotACoordinator,
            "description": "user is not coordinator in the project",
        },
        404: {
            "model": errors.ProjectNotFoundError,
            "description": "If the project is not found",
        },
    },
)
def remove_members(
    request: di.RemoveMembersRequestDependency, service: di.ProjectServiceDependency
) -> responses.RemoveMembersResponse:
    return responses.RemoveMembersResponse.from_list(
        service.remove_members(request.to_input())
    )
