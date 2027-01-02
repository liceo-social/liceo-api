from liceo.infra.adapters.rest.endpoints import RestGroupSpec, open_api_permissions
from liceo.security.common.adapters.di import has_permission

from ..adapters import di, permissions, responses

specs = RestGroupSpec(
    name="PEOPLE",
    path="/people",
    description="Operations for managing people",
)


router = specs.create_router()


@router.post(
    path="/",
    summary="Adds a new person",
    dependencies=[has_permission(permissions.PEOPLE_CREATE)],
    openapi_extra={**open_api_permissions([permissions.PEOPLE_CREATE])},
)
def add_person(
    request: di.CreatePersonRequestDependency, service: di.PersonServiceDependency
) -> responses.CreatePersonResponse | None:
    return responses.CreatePersonResponse.from_person(
        service.save_person(request.to_input())
    )


@router.put(
    path="/{id}/photo",
    summary="Updates person profile's photo",
    dependencies=[has_permission(permissions.PEOPLE_CREATE)],
    openapi_extra={**open_api_permissions([permissions.PEOPLE_CREATE])},
)
def update_photo(
    request: di.ChangePersonPhotoRequestDependency, service: di.PersonServiceDependency
):
    return responses.ChangePersonResponse.from_person(
        service.change_person_photo(request.to_input())
    )


@router.get(
    path="/{id}/photo",
    summary="Downloads person profile's photo",
    dependencies=[has_permission(permissions.PEOPLE_PHOTO_DOWNLOAD)],
    openapi_extra={**open_api_permissions([permissions.PEOPLE_PHOTO_DOWNLOAD])},
)
def download_photo(
    request: di.DownloadPhotoRequestDependency, service: di.PersonServiceDependency
):
    return responses.from_dto_to_streaming_response(
        service.download_photo(request.to_input())
    )


@router.get(
    path="/{id}",
    summary="Loads person's basic details",
    dependencies=[has_permission(permissions.PEOPLE_LOAD_BASIC_DETAILS)],
    openapi_extra={**open_api_permissions([permissions.PEOPLE_LOAD_BASIC_DETAILS])},
)
def show_person(
    request: di.LoadBasicDetailsRequestDependency, service: di.PersonServiceDependency
) -> responses.LoadPersonResponse | None:
    return responses.LoadPersonResponse.from_person(
        service.load_person(request.get_person_id())
    )


@router.put(
    path="/{id}/basic",
    summary="Updates person basic details",
    dependencies=[has_permission(permissions.PEOPLE_UPDATE_BASIC_DETAILS)],
    openapi_extra={**open_api_permissions([permissions.PEOPLE_UPDATE_BASIC_DETAILS])},
)
def update_person_basic_details(
    request: di.UpdateBasicDetailsRequestDependency, service: di.PersonServiceDependency
) -> responses.UpdateBasicDetailsResponse | None:
    return responses.UpdateBasicDetailsResponse.from_entity(
        service.update_basic_details(request.to_input())
    )


@router.get(
    path="/",
    summary="Allows to list and filter people",
    dependencies=[has_permission(permissions.PEOPLE_LIST)],
    openapi_extra={**open_api_permissions([permissions.PEOPLE_LIST])},
)
def list_people(
    request: di.FilteringPeopleRequestDependency, service: di.PersonServiceDependency
) -> responses.ListPeopleResponse:
    return responses.ListPeopleResponse.from_dto(
        dto=service.filter_people(request.to_input())
    )


@router.get(
    path="/{id}/contacts",
    summary="Gets a given person contacts",
    dependencies=[has_permission(permissions.PEOPLE_CONTACTS)],
    openapi_extra={**open_api_permissions([permissions.PEOPLE_CONTACTS])},
)
def list_contacts(
    request: di.GetContactsRequestDependency, service: di.PersonServiceDependency
) -> list[responses.ContactItemResponse]:
    return responses.GetContactsResponse.from_vo(
        service.get_person_contacts(request.get_person_id())
    )


@router.post(
    path="/{id}/contacts",
    summary="Adds a new contact to the person",
    dependencies=[has_permission(permissions.PEOPLE_CONTACTS_ADD)],
    openapi_extra={**open_api_permissions([permissions.PEOPLE_CONTACTS_ADD])},
)
def add_contact(
    request: di.AddContactRequestDependency, service: di.PersonServiceDependency
) -> responses.CreateContactResponse:
    return responses.CreateContactResponse.from_vo(
        service.add_person_contact(request.to_input())
    )


@router.get(
    path="/{id}/contacts/{contact_id}",
    summary="Gets a specific person contact",
    dependencies=[has_permission(permissions.PEOPLE_CONTACTS_SHOW)],
    openapi_extra={**open_api_permissions([permissions.PEOPLE_CONTACTS_SHOW])},
)
def show_contact(
    request: di.ShowContactRequestDependency, service: di.PersonServiceDependency
) -> responses.ContactItemResponse:
    return responses.ContactItemResponse.from_vo(
        service.get_person_contact(request.to_input())
    )


@router.put(
    path="/{id}/contacts/{contact_id}",
    summary="Updates a specific person's contact",
    dependencies=[has_permission(permissions.PEOPLE_CONTACTS_UPDATE)],
    openapi_extra={**open_api_permissions([permissions.PEOPLE_CONTACTS_UPDATE])},
)
def update_contact(
    request: di.UpdateContactRequestDependency, service: di.PersonServiceDependency
) -> responses.UpdateContactResponse:
    return responses.UpdateContactResponse.from_vo(
        service.update_person_contact(request.to_input())
    )


@router.put(
    path="/{id}/contacts/{contact_id}/is_emergency",
    summary="Marks a specific person's contact as emergency contact (swaps the previous with the new one)",
    dependencies=[has_permission(permissions.PEOPLE_CONTACTS_CHANGE_EMERGENCY)],
    openapi_extra={
        **open_api_permissions([permissions.PEOPLE_CONTACTS_CHANGE_EMERGENCY])
    },
)
def update_contact_as_emergency(
    request: di.ChangeEmergencyContactRequestDependency,
    service: di.PersonServiceDependency,
) -> responses.ChangeEmergencyContactResponse:
    return responses.ChangeEmergencyContactResponse.from_vo(
        service.change_person_emergency_contact(request.to_input())
    )


@router.delete(
    path="/{id}/contacts/{contact_id}",
    summary="Deletes a specific person's contact",
    dependencies=[has_permission(permissions.PEOPLE_CONTACTS_DELETE)],
    openapi_extra={**open_api_permissions([permissions.PEOPLE_CONTACTS_DELETE])},
)
def delete_contact(
    request: di.DeleteContactRequestDependency, service: di.PersonServiceDependency
) -> responses.DeleteContactResponse:
    return responses.ContactItemResponse.from_vo(
        service.delete_person_contact(request.to_input())
    )


@router.get(
    path="/{id}/nationalities",
    summary="Shows all person's nationality entries",
    dependencies=[has_permission(permissions.PEOPLE_NATIONALITIES)],
    openapi_extra={**open_api_permissions([permissions.PEOPLE_NATIONALITIES])},
)
def list_nationalities(
    request: di.GetNationalitiesRequestDependency, service: di.PersonServiceDependency
) -> list[responses.NationalityResponse]:
    return responses.GetNationalitiesResponse.from_vo(
        service.get_person_nationalities(request.to_vo())
    )


@router.post(
    path="/{id}/nationalities",
    summary="Adds a new person's nationality",
    dependencies=[has_permission(permissions.PEOPLE_NATIONALITIES_ADD)],
    openapi_extra={**open_api_permissions([permissions.PEOPLE_NATIONALITIES_ADD])},
)
def add_nationality(
    request: di.AddNationalityRequestDependency, service: di.PersonServiceDependency
) -> responses.NationalityIdResponse:
    return responses.NationalityIdResponse.from_vo(
        service.add_nationality(request.to_input())
    )


@router.get(
    path="/{id}/nationalities/{nationality_id}",
    summary="Shows a person's nationality entry",
    dependencies=[has_permission(permissions.PEOPLE_NATIONALITIES_SHOW)],
    openapi_extra={**open_api_permissions([permissions.PEOPLE_NATIONALITIES_SHOW])},
)
def show_nationality(
    request: di.GetNationalityRequestDependency, service: di.PersonServiceDependency
) -> responses.NationalityResponse:
    return responses.NationalityResponse.from_vo(
        service.get_nationality(request.to_input())
    )


@router.put(
    path="/{id}/nationalities/{nationality_id}",
    summary="Updates a person's nationality entry",
    dependencies=[has_permission(permissions.PEOPLE_NATIONALITIES_UPDATE)],
    openapi_extra={**open_api_permissions([permissions.PEOPLE_NATIONALITIES_UPDATE])},
)
def update_nationality(
    request: di.UpdateNationalityRequestDependency, service: di.PersonServiceDependency
) -> responses.NationalityIdResponse:
    return responses.NationalityIdResponse.from_vo(
        service.update_nationality(request.to_input())
    )


@router.delete(
    path="/{id}/nationalities/{nationality_id}",
    summary="Updates a person's nationality entry",
    dependencies=[has_permission(permissions.PEOPLE_NATIONALITIES_DELETE)],
    openapi_extra={**open_api_permissions([permissions.PEOPLE_NATIONALITIES_DELETE])},
)
def delete_nationality(
    request: di.DeleteNationalityRequestDependency, service: di.PersonServiceDependency
) -> responses.NationalityIdResponse:
    return responses.NationalityIdResponse.from_vo(
        service.delete_nationality(request.to_input())
    )
