from typing import Annotated

from fastapi import Body, Depends, Path, Query

from liceo.contracts.projects import (
    AddMemberToProjectsPort,
    IsCoordinatorInProjectsPort,
)
from liceo.infra.adapters.di import (
    ConnectionFactoryDependency,
    ConnectionManagerDependency,
    EventStoreDependency,
    TransactionManagerDependency,
)
from liceo.projects.adapters.ports import (
    AddMemberToProjectsPortImpl,
    IsCoordinatorInProjectsPortImpl,
)
from liceo.security.common.adapters.di import UserInfo
from liceo.security.users.adapters.di import UsersServiceDependency

from ..adapters import repository, requests, service
from ..application.repository import ProjectRepository
from ..application.service import ProjectService

# ------ REPOSITORIES


def create_project_repository(
    factory: ConnectionFactoryDependency,
) -> ProjectRepository:
    return repository.SQLProjectRepository(factory=factory)


ProjectRepositoryDependency = Annotated[
    ProjectRepository, Depends(create_project_repository)
]

# ------ PORTS


def create_add_member_to_projects_port(
    project_repository: ProjectRepositoryDependency, event_store: EventStoreDependency
) -> AddMemberToProjectsPort:
    return AddMemberToProjectsPortImpl(
        projects=project_repository, event_store=event_store
    )


AddMemberToProjectsPortDependency = Annotated[
    AddMemberToProjectsPort, Depends(create_add_member_to_projects_port)
]


def create_is_coordinator_in_projects_port(
    project_repository: ProjectRepositoryDependency,
) -> IsCoordinatorInProjectsPort:
    return IsCoordinatorInProjectsPortImpl(projects=project_repository)


IsCoordinatorInProjectsPortDependency = Annotated[
    IsCoordinatorInProjectsPort, Depends(create_is_coordinator_in_projects_port)
]

# ------ SERVICES


def create_project_service(
    projects: ProjectRepositoryDependency,
    users: UsersServiceDependency,
    transaction_manager_factory: TransactionManagerDependency,
    connection_manager_factory: ConnectionManagerDependency,
    event_store: EventStoreDependency,
    is_coordinator_in_projects_port: IsCoordinatorInProjectsPortDependency,
    add_member_to_projects_port: AddMemberToProjectsPortDependency,
) -> ProjectService:
    return service.DatabaseAwareProjectService(
        projects=projects,
        users=users,
        transaction_manager_factory=transaction_manager_factory,
        connection_manager_factory=connection_manager_factory,
        event_store=event_store,
        is_coordinator_in_projects_port=is_coordinator_in_projects_port,
        add_member_to_projects_port=add_member_to_projects_port,
    )


ProjectServiceDependency = Annotated[ProjectService, Depends(create_project_service)]

# ------ REQUESTS


def create_project_request(
    user_info: UserInfo, details: requests.CreateProjectDetails = Body()
) -> requests.CreateProjectRequest:
    return requests.CreateProjectRequest(created_by=user_info, details=details)


CreateProjectRequestDependency = Annotated[
    requests.CreateProjectRequest, Depends(create_project_request)
]


ListProjectsRequestDependency = Annotated[requests.ListProjectsRequest, Query()]


def created_add_project_member_request(
    user_info: UserInfo,
    project_id: str = Path(),
    payload: requests.AddMembersToProjectBody = Body(),
):
    return requests.AddMembersToProjectRequest(
        created_by=user_info, project_id=project_id, members=payload
    )


AddMembersToProjectRequestDependency = Annotated[
    requests.AddMembersToProjectRequest, Depends(created_add_project_member_request)
]


def create_add_coordinator_request(
    user_info: UserInfo,
    project_id: str = Path(),
    payload: requests.AddCoordinatorPayload = Body(),
):
    return requests.AddCoordinatorsToProjectRequest(
        project_id=project_id, payload=payload, added_by=user_info, is_owner=False
    )


AddCoordinatorRequestDependency = Annotated[
    requests.AddCoordinatorsToProjectRequest, Depends(create_add_coordinator_request)
]


FindAllCoordinatorsByProjectsRequestDependency = Annotated[
    requests.FindAllCoordinatorsByProjectsRequest, Body()
]


def create_add_cycle() -> requests.AddCycleRequest:
    pass


AddCycleRequestDependency = Annotated[
    requests.AddCycleRequest, Depends(create_add_cycle)
]


def create_remove_members_from_project(
    user_info: UserInfo,
    project_id: str = Path(),
    cycle_id: str = Path(),
    payload: requests.RemoveMembersPayload = Body(),
):
    return requests.RemoveMembersRequest(
        project_id=project_id,
        cycle_id=cycle_id,
        removed_by=user_info.id,
        ids=payload.ids,
    )


RemoveMembersRequestDependency = Annotated[
    requests.RemoveMembersRequest, Depends(create_remove_members_from_project)
]


def create_remove_coordinators_from_project(
    user_info: UserInfo,
    project_id: str = Path(),
    payload: requests.RemoveCoordinatorsPayload = Body(),
):
    return requests.RemoveCoordinatorsRequest(
        project_id=project_id,
        coordinator_ids=payload.coordinator_ids,
        removed_by=user_info.id,
    )


RemoveCoordinatorsRequestDependency = Annotated[
    requests.RemoveCoordinatorsRequest, Depends(create_remove_coordinators_from_project)
]
