from fastapi import Depends, Body, Query
from typing import Annotated
from liceo.infra.adapters.di import ConnectionFactoryDependency, ConnectionManagerDependency, TransactionManagerDependency, EventStoreDependency
from liceo.security.common.adapters.di import UserInfo
from liceo.people.contacts.adapters.di import PersonContactServiceDependency
from liceo.people.identifications.adapters.di import PersonIdentificationServiceDependency
from liceo.people.projects.adapters.di import ProjectServiceDependency

from . import requests
from ..application import service, repository
from ..adapters.repository import SQLPersonRepository, SQLPeopleImagesRepository
from ..adapters.service import DatabasePersonService

# --- REPOSITORIES


def create_person_repository(factory: ConnectionFactoryDependency):
    return SQLPersonRepository(factory=factory)


PersonRepositoryDependency = Annotated[repository.PersonRepository, Depends(
    create_person_repository)]


def create_person_images_repository(factory: ConnectionFactoryDependency):
    return SQLPeopleImagesRepository(factory=factory)

PeopleImagesRepositoryDependency = Annotated[repository.PeopleImagesRepository, Depends(create_person_images_repository)]

# --- SERVICE


def create_person_service(
        connection_manager_factory: ConnectionManagerDependency,
        transaction_manager_factory: TransactionManagerDependency,
        people: PersonRepositoryDependency,
        contacts: PersonContactServiceDependency,
        projects: ProjectServiceDependency,
        images: PeopleImagesRepositoryDependency,
        identifications: PersonIdentificationServiceDependency,
        event_store: EventStoreDependency
):
    return DatabasePersonService(
        connection_manager_factory=connection_manager_factory,
        transaction_manager_factory=transaction_manager_factory,
        people=people,
        contacts=contacts,
        projects=projects,
        images=images,
        identifications=identifications,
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


FilteringPeopleRequestDependency = Annotated[requests.FilteringPeopleRequest, Query()]