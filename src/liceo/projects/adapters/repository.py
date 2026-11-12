from datetime import datetime
from typing import override

from shortuuid import uuid

from liceo.infra.domain.vo import Paged, Pagination
from liceo.labs.db.sql import SQLRepository, sql

from ..adapters import mappers
from ..application.repository import ProjectRepository
from ..domain import entities, vo


class SQLProjectRepository(ProjectRepository, SQLRepository):
    @override
    def generate_id(self) -> vo.ProjectId:
        return vo.ProjectId(uuid())

    @sql(mappers.from_row_to_project)
    def find_project_by_id(self, id: str) -> entities.Project | None:
        return None

    @override
    def save_project(self, project: entities.Project) -> entities.Project:
        self._get_connection().execute(
            self.resolve_sql(self.save_project),
            params={
                "id": project.id.id,
                "version": project._version,
                "name": project.name,
                "description": project.description,
                "created_by": project.created_by.id,
                "created_at": project.created_at,
            },
        )
        return project

    @override
    def filter_projects_by_name(
        self, name: str | None, pagination: Pagination
    ) -> Paged[entities.Project]:
        sql = self.resolve_sql(self.filter_projects_by_name)
        params: dict = {"max": pagination.max, "offset": pagination.get_offset()}

        if name:
            params.update({"name": f"%{name}%"})

        result = self._get_connection().all(
            self.sql_optimize_params(sql, params), params
        )
        transformed = list(map(mappers.from_row_to_project, result))
        return Paged(
            total=result[0]["total_count"] if result else 0,
            data=[t for t in transformed if t],
        )

    def add_coordinator_to_project(
        self, project_coordinator: vo.ProjectCoordinator
    ) -> vo.ProjectCoordinator | None:
        self._get_connection().execute(
            sql=self.resolve_sql(self.add_coordinator_to_project),
            params={
                "project_id": project_coordinator.project_id.id,
                "user_id": project_coordinator.user_id.id,
                "is_owner": project_coordinator.is_owner,
                "created_by": project_coordinator.created_by.id,
                "created_at": datetime.now(),
            },
        )
        return project_coordinator

    def mark_updated(self, project: entities.Project) -> entities.Project:
        self._get_connection().execute(
            sql=self.resolve_sql(self.mark_updated),
            params={
                "project_id": project.id.id,
                "version": project._version,
                "last_updated_at": project.last_updated_at,
                "last_updated_by": project.last_updated_by,
            },
        )
        return project

    def find_all_coordinators_by_project_ids(
        self, project_ids: list[str]
    ) -> Paged[vo.ProjectCoordinator]:
        sql = self.resolve_sql(self.find_all_coordinators_by_project_ids)
        rows = self._get_connection().all(sql=sql, params={"ids": project_ids})

        if not rows or len(rows) <= 0:
            return Paged.empty()

        return Paged(
            total=rows[0]["total_count"],
            data=list(map(mappers.from_row_to_project_coordinator, rows)),
        )

    def is_coordinator_in_projects(
        self, coordinator_id: str, project_ids: list[str]
    ) -> bool:
        return self._get_connection().as_bool(
            sql=self.resolve_sql(self.is_coordinator_in_projects),
            params={
                "project_ids": project_ids,
                "user_id": coordinator_id,
                "expected_count": len(project_ids),
            },
        )

    def add_member_to_project(self, membership: vo.ProjectMember) -> vo.ProjectMember:
        self._get_connection().execute(
            sql=self.resolve_sql(self.add_member_to_project),
            params={
                "project_id": membership.project_id.id,
                "person_id": membership.person_id.id,
                "created_by": membership.added_by.id,
                "created_at": datetime.now(),
            },
        )
        return membership
