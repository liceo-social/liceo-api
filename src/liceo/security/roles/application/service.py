from abc import ABC, abstractmethod
from liceo.infra.domain.vo import Paged, Pagination
from .dtos import (
    RoleDTO,
    CreateRoleDTO,
    UpdateRoleDetailsDTO,
    UpdateRolePermissionsDTO,
    DeleteRoleDTO,
    ShowRoleDTO,
    FullRoleDTO,
)
from ..domain.entities import Role


class RolesService(ABC):
    @abstractmethod
    def show(self, dto: ShowRoleDTO) -> FullRoleDTO | None:
        pass

    @abstractmethod
    def list(self, pagination: Pagination) -> Paged[RoleDTO]:
        pass

    @abstractmethod
    def create_role(self, dto: CreateRoleDTO) -> RoleDTO:
        pass

    @abstractmethod
    def update_role_details(self, dto: UpdateRoleDetailsDTO) -> Role | None:
        pass

    @abstractmethod
    def update_role_permissions(self, dto: UpdateRolePermissionsDTO) -> Role | None:
        pass

    @abstractmethod
    def delete_role(self, dto: DeleteRoleDTO) -> Role | None:
        pass
