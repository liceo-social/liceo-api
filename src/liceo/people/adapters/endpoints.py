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
def create(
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
    path="/{id}/basic",
    summary="Loads person's basic details",
    dependencies=[has_permission(permissions.PEOPLE_LOAD_BASIC_DETAILS)],
    openapi_extra={**open_api_permissions([permissions.PEOPLE_LOAD_BASIC_DETAILS])},
)
def load_basic_details(
    request: di.LoadBasicDetailsRequestDependency, service: di.PersonServiceDependency
) -> responses.LoadBasicDetailsResponse | None:
    return responses.LoadBasicDetailsResponse.from_person(
        service.load_person(request.get_person_id())
    )


@router.put(
    path="/{id}/basic",
    summary="Updates person basic details",
    dependencies=[has_permission(permissions.PEOPLE_UPDATE_BASIC_DETAILS)],
    openapi_extra={**open_api_permissions([permissions.PEOPLE_UPDATE_BASIC_DETAILS])},
)
def update_basic_details(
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
def list(
    request: di.FilteringPeopleRequestDependency, service: di.PersonServiceDependency
) -> responses.ListPeopleResponse:
    return responses.ListPeopleResponse.from_dto(
        dto=service.filter_people(request.to_input())
    )
