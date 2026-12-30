from liceo.infra.adapters.rest.endpoints import RestGroupSpec, open_api_permissions
from liceo.security.common.adapters.di import has_permission

from ..adapters import di, permissions, responses

specs = RestGroupSpec(
    name="MASTER",
    path="/master",
    description="Master data",
)


router = specs.create_router()


@router.get(
    path="/contact_relationship_types",
    summary="Lists all possible contact relationships types",
    dependencies=[has_permission(permissions.MASTER_DATA_READ)],
    openapi_extra={**open_api_permissions([permissions.MASTER_DATA_READ])},
)
def contact_types(service: di.MasterServiceDependency) -> list[responses.Option]:
    return service.list_relationship_types()


@router.get(
    path="/contact_types",
    summary="Lists contact types",
    dependencies=[has_permission(permissions.MASTER_DATA_READ)],
    openapi_extra={**open_api_permissions([permissions.MASTER_DATA_READ])},
)
def contact_types(service: di.MasterServiceDependency) -> list[responses.Option]:
    return service.list_contact_types()


@router.get(
    path="/countries",
    summary="Lists all countries",
    dependencies=[has_permission(permissions.MASTER_DATA_READ)],
    openapi_extra={**open_api_permissions([permissions.MASTER_DATA_READ])},
)
def countries(service: di.MasterServiceDependency) -> list[responses.Option]:
    return service.list_countries()


@router.get(
    path="/genres",
    summary="Lists genres",
    dependencies=[has_permission(permissions.MASTER_DATA_READ)],
    openapi_extra={**open_api_permissions([permissions.MASTER_DATA_READ])},
)
def contact_types(service: di.MasterServiceDependency) -> list[responses.Option]:
    return service.list_genres()


@router.get(
    path="/nationality_types",
    summary="Lists all possible nationality types of getting a nationality",
    dependencies=[has_permission(permissions.MASTER_DATA_READ)],
    openapi_extra={**open_api_permissions([permissions.MASTER_DATA_READ])},
)
def contact_types(service: di.MasterServiceDependency) -> list[responses.Option]:
    return service.list_nationality_types()


@router.get(
    path="/sex",
    summary="Lists sex options",
    dependencies=[has_permission(permissions.MASTER_DATA_READ)],
    openapi_extra={**open_api_permissions([permissions.MASTER_DATA_READ])},
)
def contact_types(service: di.MasterServiceDependency) -> list[responses.Option]:
    return service.list_sex()
