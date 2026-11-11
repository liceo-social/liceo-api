from liceo.infra.adapters.rest.endpoints import RestGroupSpec, open_api_permissions
from liceo.security.common.adapters.di import has_permission
from ...people.adapters import permissions, responses
from ...people.adapters import di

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
    openapi_extra={**open_api_permissions([permissions.PEOPLE_CREATE])}
)
def create(
    request: di.CreatePersonRequestDependency,
    service: di.PersonServiceDependency
) -> responses.CreatePersonResponse | None:
    responses.CreatePersonResponse.from_person(service.save_person(request.to_dto()))


@router.put(
    path="/{id}/photo",
    summary="Changes person profile's photo",
    dependencies=[has_permission(permissions.PEOPLE_CREATE)],
    openapi_extra={**open_api_permissions([permissions.PEOPLE_CREATE])}
)
def change_photo(
    request: di.ChangePersonPhotoRequestDependency,
    service: di.PersonServiceDependency
):
    return responses.ChangePersonResponse.from_person(service.change_person_photo(request.to_dto()))


@router.get(
    path="/",
    summary="Allows to list and filters people",
    dependencies=[has_permission(permissions.PEOPLE_LIST)],
    openapi_extra={**open_api_permissions([permissions.PEOPLE_LIST])}
)
def list_people(
    request: di.FilteringPeopleRequestDependency,
    service: di.PersonServiceDependency
) -> responses.ListPeopleResponse:
    return responses.ListPeopleResponse.from_dto(dto=service.filter_people(request.toDTO()))

