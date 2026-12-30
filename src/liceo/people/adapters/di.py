from typing import Annotated

from fastapi import Body, Depends, File, Path, Query, UploadFile

from liceo.infra.adapters.di import (
    ConnectionFactoryDependency,
    ConnectionManagerDependency,
    EventStoreDependency,
    TransactionManagerDependency,
)
from liceo.projects.adapters.di import (
    AddMemberToProjectsPortDependency,
    IsCoordinatorInProjectsPortDependency,
)
from liceo.security.common.adapters.di import UserInfo
from liceo.storage.adapters.di import StorageDependency

from ..adapters import requests
from ..application import repository, service
from .repository import SQLPersonRepository
from .service import DatabasePersonService

# --- REPOSITORIES


def create_person_repository(factory: ConnectionFactoryDependency):
    return SQLPersonRepository(factory=factory)


PersonRepositoryDependency = Annotated[
    repository.PersonRepository, Depends(create_person_repository)
]

# --- SERVICE


def create_person_service(
    connection_manager_factory: ConnectionManagerDependency,
    transaction_manager_factory: TransactionManagerDependency,
    repository: PersonRepositoryDependency,
    storage: StorageDependency,
    event_store: EventStoreDependency,
    is_coordinator_in_projects_port: IsCoordinatorInProjectsPortDependency,
    add_member_to_projects_port: AddMemberToProjectsPortDependency,
):
    return DatabasePersonService(
        connection_manager_factory=connection_manager_factory,
        transaction_manager_factory=transaction_manager_factory,
        storage=storage,
        repository=repository,
        event_store=event_store,
        is_coordinator_in_projects_port=is_coordinator_in_projects_port,
        add_member_to_projects_port=add_member_to_projects_port,
    )


PersonServiceDependency = Annotated[
    service.PersonService, Depends(create_person_service)
]

# --- REQUEST


def create_person_request(
    user: UserInfo, details: requests.CreatePersonDetails = Body()
):
    return requests.CreatePersonRequest(user=user, details=details)


CreatePersonRequestDependency = Annotated[
    requests.CreatePersonRequest, Depends(create_person_request)
]


async def create_change_photo_request(
    user: UserInfo, id: str = Path(), file: UploadFile = File("photo")
):
    return requests.ChangePersonPhotoRequest(
        id=id,
        filename=file.filename,
        filetype=file.content_type,
        content=await file.read(),
        changed_by=user,
    )


ChangePersonPhotoRequestDependency = Annotated[
    requests.ChangePersonPhotoRequest, Depends(create_change_photo_request)
]


FilteringPeopleRequestDependency = Annotated[requests.FilteringPeopleRequest, Query()]


def create_load_basic_details_request(id: str = Path()):
    return requests.LoadBasicDetailsRequest(id=id)


LoadBasicDetailsRequestDependency = Annotated[
    requests.LoadBasicDetailsRequest, Depends(create_load_basic_details_request)
]


def update_basic_details_request(
    user: UserInfo, id: str = Path(), details: requests.UpdatePersonDetails = Body()
):
    return requests.UpdateBasicDetailsRequest(user=user, person_id=id, details=details)


UpdateBasicDetailsRequestDependency = Annotated[
    requests.UpdateBasicDetailsRequest, Depends(update_basic_details_request)
]


def create_download_photo_request(user: UserInfo, id: str = Path()):
    return requests.DownloadPhotoRequest(person_id=id, downloaded_by=user.id)


DownloadPhotoRequestDependency = Annotated[
    requests.DownloadPhotoRequest, Depends(create_download_photo_request)
]


def create_get_contacts_request(id: str = Path()):
    return requests.GetContactsRequest(id=id)


GetContactsRequestDependency = Annotated[
    requests.GetContactsRequest, Depends(create_get_contacts_request)
]


def create_delete_contact_request(id: str = Path(), contact_id: str = Path()):
    return requests.DeleteContactRequest(person_id=id, contact_id=contact_id)


DeleteContactRequestDependency = Annotated[
    requests.DeleteContactRequest, Depends(create_delete_contact_request)
]


def create_create_contact_request(
    user: UserInfo, contact: requests.ContactFields = Body(), id: str = Path()
):
    return requests.AddContactRequest(
        person_id=id,
        added_by=user.id,
        name=contact.name,
        type=contact.type,
        relationship=contact.relationship,
        is_emergency=contact.is_emergency,
        value=contact.value,
        notes=contact.notes,
    )


AddContactRequestDependency = Annotated[
    requests.AddContactRequest, Depends(create_create_contact_request)
]


def create_update_contact_request(
    user: UserInfo,
    contact: requests.ContactFields = Body(),
    id: str = Path(),
    contact_id: str = Path(),
):
    return requests.UpdateContactRequest(
        person_id=id,
        contact_id=contact_id,
        updated_by=user.id,
        name=contact.name,
        type=contact.type,
        relationship=contact.relationship,
        is_emergency=contact.is_emergency,
        value=contact.value,
        notes=contact.notes,
    )


UpdateContactRequestDependency = Annotated[
    requests.UpdateContactRequest, Depends(create_update_contact_request)
]


def create_show_contact_request(
    id: str = Path(), contact_id: str = Path()
) -> requests.ShowContactRequest:
    return requests.ShowContactRequest(id=id, contact_id=contact_id)


ShowContactRequestDependency = Annotated[
    requests.ShowContactRequest, Depends(create_show_contact_request)
]


def create_change_emergency_contact_request(
    user: UserInfo, id: str = Path(), contact_id: str = Path()
):
    return requests.ChangeEmergencyContactRequest(
        id=id, contact_id=contact_id, changed_by=user.id
    )


ChangeEmergencyContactRequestDependency = Annotated[
    requests.ChangeEmergencyContactRequest,
    Depends(create_change_emergency_contact_request),
]


def create_add_nationality_request_dependency(
    user: UserInfo,
    person_id: str = Path(),
    nationality: requests.NationalityFields = Body(),
):
    return requests.AddNationalityRequest(
        person_id=person_id, added_by=user.id
    ).from_nationality(nationality)


AddNationalityRequestDependency = Annotated[
    requests.AddNationalityRequest, Depends(create_add_nationality_request_dependency)
]


def create_update_nationality_request_dependency(
    user: UserInfo,
    person_id: str = Path(),
    nationality_id: str = Path(),
    nationality: requests.NationalityFields = Body(),
):
    return requests.UpdateNationalityRequest(
        updated_by=user.id, person_id=person_id, nationality_id=nationality_id
    ).from_nationality(nationality)


UpdateNationalityRequestDependency = Annotated[
    requests.UpdateNationalityRequest,
    Depends(create_update_nationality_request_dependency),
]


def create_get_nationality_request_dependency(
    person_id: str = Path(), nationality_id: str = Path()
):
    return requests.GetNationalityRequest(
        person_id=person_id, nationality_id=nationality_id
    )


GetNationalityRequestDependency = Annotated[
    requests.GetNationalityRequest, Depends(create_get_nationality_request_dependency)
]


def create_delete_nationality_request_dependency(
    user: UserInfo, person_id: str = Path(), nationality_id: str = Path()
):
    return requests.DeleteNationalityRequest(
        deleted_by=user.id, person_id=person_id, nationality_id=nationality_id
    )


DeleteNationalityRequestDependency = Annotated[
    requests.DeleteNationalityRequest,
    Depends(create_delete_nationality_request_dependency),
]


def create_get_nationalities_request_dependency(person_id: str = Path()):
    return requests.GetNationalitiesRequest(person_id=person_id)


GetNationalitiesRequestDependency = Annotated[
    requests.GetNationalitiesRequest,
    Depends(create_get_nationalities_request_dependency),
]
