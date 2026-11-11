from fastapi import Depends, Body, Query, UploadFile, Path, File
from typing import Annotated
from liceo.infra.adapters.di import ConnectionFactoryDependency, ConnectionManagerDependency, TransactionManagerDependency, EventStoreDependency
from liceo.security.common.adapters.di import UserInfo
from liceo.projects.adapters.di import ProjectServiceDependency
from liceo.storage.adapters.di import StorageDependency

from ...people.adapters import requests
from ..application import service
from .repository import SQLPersonRepository
from .service import DatabasePersonService
from ..application import repository

# --- REPOSITORIES


def create_person_repository(factory: ConnectionFactoryDependency):
    return SQLPersonRepository(factory=factory)


PersonRepositoryDependency = Annotated[repository.PersonRepository, Depends(
    create_person_repository)]

# --- SERVICE


def create_person_service(
        connection_manager_factory: ConnectionManagerDependency,
        transaction_manager_factory: TransactionManagerDependency,
        repository: PersonRepositoryDependency,
        projects: ProjectServiceDependency,
        storage: StorageDependency,
        event_store: EventStoreDependency
):
    return DatabasePersonService(
        connection_manager_factory=connection_manager_factory,
        transaction_manager_factory=transaction_manager_factory,
        projects=projects,
        storage=storage,
        repository=repository,
        event_store=event_store)


PersonServiceDependency = Annotated[service.PersonService, Depends(
    create_person_service)]

# --- REQUEST


def create_person_request(
        user: UserInfo,
        details: requests.CreatePersonDetails = Body()
):
    return requests.CreatePersonRequest(
        user=user,
        details=details
    )


CreatePersonRequestDependency = Annotated[requests.CreatePersonRequest, Depends(
    create_person_request)]


async def create_change_photo_request(
    user: UserInfo,
    id: str = Path(),
    file: UploadFile = File("photo")
):
    return requests.ChangePersonPhotoRequest(
        id=id,
        filename=file.filename,
        filetype=file.content_type,
        content=await file.read(),
        changed_by=user
    )

ChangePersonPhotoRequestDependency = Annotated[requests.ChangePersonPhotoRequest, Depends(create_change_photo_request)]


FilteringPeopleRequestDependency = Annotated[requests.FilteringPeopleRequest, Query()]