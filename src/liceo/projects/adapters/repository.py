from datetime import datetime
from typing import override

from shortuuid import uuid

from liceo.infra.domain.vo import Paged, Pagination
from liceo.infra.domain.entities import AuditInfo
from liceo.labs.db.sql import SQLRepository, sql

from ..application.repository import ProjectRepository
from ..domain import entities, vo


class RowMappers:
    @staticmethod
    def to_cycle(cls, row: dict) -> vo.ProjectCycle:
        return vo.ProjectCycle(
            id=vo.ProjectCycleId(row["id"]),
            is_active=row["is_active"],
            active_since=row["active_since"],
            active_until=row["active_until"],
            created_at=row["created_at"],
            created_by=row["created_by"],
            name=row["name"],
            project_id=row["project_id"],
            members=[],
        )

    @staticmethod
    def to_coordinator(cls, row: dict) -> vo.ProjectCoordinator:
        return vo.ProjectCoordinator(
            project_id=vo.ProjectId(row["project_id"]),
            user_id=vo.UserId(row["user_id"]),
            is_owner=row["is_owner"],
            created_by=vo.UserId(row["created_by"]),
        )

    @staticmethod
    def to_project(cls, row: dict) -> entities.Project | None:
        if not row:
            return
        project = entities.Project(id=vo.ProjectId(id=row["id"]))
        project._version = row["version"]
        project.name = row["name"]
        project.description = row["description"]
        project.audit = AuditInfo(created_by=vo.UserId(row["created_by"]))
        project.audit.created_at = row["created_at"]

        if row.get("coordinators", None):
            for coordinator in row["coordinators"]:
                project.coordinators.append(RowMappers.to_coordinator(coordinator))

        if row.get("cycles", None):
            for cycle in row["cycles"]:
                project.cycles.append(RowMappers.to_cycle(cycle))

        return project


class SQLProjectRepository(ProjectRepository, SQLRepository):
    @override
    def generate_id(self) -> vo.ProjectId:
        return vo.ProjectId(uuid())

    @sql(RowMappers.from_row_to_project)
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
        transformed = list(map(RowMappers.to_project, result))
        return Paged(
            total=result[0]["total_count"] if result else 0,
            data=[t for t in transformed if t],
        )

    def add_coordinators_to_project(
        self, coordinators: list[vo.ProjectCoordinator]
    ) -> list[vo.ProjectCoordinator]:
        self._get_connection().execute(
            sql=self.resolve_sql(self.add_coordinators_to_project),
            params=[
                {
                    "project_id": coordinator.project_id.id,
                    "user_id": coordinator.user_id.id,
                    "is_owner": coordinator.is_owner,
                    "created_by": coordinator.created_by.id,
                    "created_at": datetime.now(),
                }
                for coordinator in coordinators
            ],
        )
        return coordinators

    def mark_updated(self, project: entities.Project) -> entities.Project:
        self._get_connection().execute(
            sql=self.resolve_sql(self.mark_updated),
            params={
                "project_id": project.id.id,
                "version": project._version,
                "last_updated_at": project.last_updated_at,
                "last_updated_by": project.last_updated_by.id,
            },
        )
        return project

    def find_all_coordinators_by_project_ids(
        self, project_ids: list[vo.ProjectId]
    ) -> Paged[vo.ProjectCoordinator]:
        sql = self.resolve_sql(self.find_all_coordinators_by_project_ids)
        rows = self._get_connection().all(
            sql=sql, params={"ids": [id.id for id in project_ids]}
        )

        if not rows or len(rows) <= 0:
            return Paged.empty()

        return Paged(
            total=rows[0]["total_count"],
            data=list(map(RowMappers.to_coordinator, rows)),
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

    def _add_people_members_to_cycle(
        self,
        project_id: str,
        cycle_id: str,
        ids: list[vo.ProjectCycleMemberId],
        added_by: str,
    ) -> list[vo.ProjectCycleMemberId]:
        if not ids:
            return []

        rows = self._get_connection().execute(
            sql=self.resolve_sql(self._add_people_members_to_cycle),
            params=[
                {
                    "project_id": project_id,
                    "cycle_id": cycle_id,
                    "person_id": person_id.id,
                    "created_by": added_by,
                    "created_at": datetime.now(),
                }
                for person_id in ids
            ],
        )

        return [vo.ProjectCycleMemberId(row[0], vo.MemberType.PERSON) for row in rows]

    def _add_users_members_to_cycle(
        self,
        project_id: str,
        cycle_id: str,
        ids: list[vo.ProjectCycleMemberId],
        added_by: str,
    ) -> list[vo.ProjectCycleMemberId]:
        if not ids:
            return []

        rows = self._get_connection().execute(
            sql=self.resolve_sql(self._add_people_members_to_cycle),
            params=[
                {
                    "project_id": project_id,
                    "cycle_id": cycle_id,
                    "user_id": user_id.id,
                    "created_by": added_by,
                    "created_at": datetime.now(),
                }
                for user_id in ids
            ],
        )
        return [vo.ProjectCycleMemberId(row[0], vo.MemberType.USER) for row in rows]

    def add_members_to_cycle(
        self,
        project_id: str,
        cycle_id: str,
        ids: list[vo.ProjectCycleMemberId],
        added_by: str,
    ) -> list[vo.ProjectCycleMemberId]:
        people_inserted = self._add_people_members_to_cycle(
            project_id=project_id,
            cycle_id=cycle_id,
            ids=[id for id in ids if id.type == vo.MemberType.PERSON],
            added_by=added_by,
        )

        users_inserted = self._add_users_members_to_cycle(
            project_id=project_id,
            cycle_id=cycle_id,
            ids=[id for id in ids if id.type == vo.MemberType.USER],
            added_by=added_by,
        )

        return [*people_inserted, *users_inserted]

    def _remove_members_of_type_person_from_cycle(
        self,
        ids: list[str],
        project_id: str,
        cycle_id: str,
        removed_by: str,
    ):
        if not ids:
            return []
        removed = self._get_connection().execute(
            sql=self.resolve_sql(self._remove_members_of_type_person_from_cycle),
            params={"project_id": project_id, "cycle_id": cycle_id},
            expanded_params={"ids": ids},
        )
        return [
            vo.ProjectCycleMember(
                id=vo.ProjectCycleMemberId(id=person_id, type=vo.MemberType.PERSON),
                added_by=vo.UserId(removed_by),
            )
            for project, cycle, person_id in removed
        ]

    def _remove_members_of_type_user_from_cycle(
        self,
        ids: list[str],
        project_id: str,
        cycle_id: str,
        removed_by: str,
    ):
        if not ids:
            return []
        removed = self._get_connection().execute(
            sql=self.resolve_sql(self._remove_members_of_type_user_from_cycle),
            params={"project_id": project_id, "cycle_id": cycle_id},
            expanded_params={"ids": ids},
        )
        return [
            vo.ProjectCycleMember(
                id=vo.ProjectCycleMemberId(id=user_id, type=vo.MemberType.USER),
                added_by=vo.UserId(removed_by),
            )
            for project, cycle, user_id in removed
        ]

    def remove_members_from_cycle(
        self,
        project_id: str,
        cycle_id: str,
        ids: list[vo.ProjectCycleMemberId],
        removed_by: str,
    ) -> list[vo.ProjectCycleMember]:
        removed_people = self._remove_members_of_type_person_from_cycle(
            ids=[id.id for id in ids if id.type == vo.MemberType.PERSON],
            project_id=project_id,
            cycle_id=cycle_id,
            removed_by=removed_by,
        )

        removed_users = self._remove_members_of_type_user_from_cycle(
            ids=[id.id for id in ids if id.type == vo.MemberType.USER],
            project_id=project_id,
            cycle_id=cycle_id,
            removed_by=removed_by,
        )

        return [*removed_people, *removed_users]

    def remove_coordinators_from_project(
        self, project_id: str, coordinator_ids: list[str], removed_by: str
    ) -> list[vo.ProjectCoordinator]:
        removed_rows = self._get_connection().execute(
            sql=self.resolve_sql(self.remove_coordinators_from_project),
            params={"project_id": project_id},
            expanded_params={"coordinator_ids": coordinator_ids},
        )
        return [
            vo.ProjectCoordinator(
                project_id=vo.ProjectId(project),
                user_id=vo.UserId(user),
                created_by=vo.UserId(removed_by),
                is_owner=is_owner,
            )
            for project, user, is_owner in removed_rows
        ]

    def add_cycle(self, cycle: vo.ProjectCycle) -> vo.ProjectCycleId:
        result = self._get_connection().one(
            sql=self.resolve_sql(self.add_cycle),
            params={
                "id": self.generate_id().id,
                "name": cycle.name,
                "project_id": cycle.project_id.id,
                "created_by": cycle.created_by.id,
                "is_active": cycle.is_active,
                "created_at": datetime.now(),
            },
        )

        return vo.ProjectCycleId(result["id"])

    def update_cycles_to_not_active(self, project_id: vo.ProjectId) -> int:
        result = self._get_connection().execute(
            sql=self.resolve_sql(self.update_cycles_to_not_active),
            params={"project_id": project_id.id},
        )

        return result.rowcount

    def load_cycle(self, id: vo.ProjectCycleId) -> vo.ProjectCycle | None:
        row = self._get_connection().one(
            sql=self.resolve_sql(self.load_cycle), params={"id": id.id}
        )

        if not row:
            return

        return vo.ProjectCycle(
            id=vo.ProjectCycleId(row["id"]),
            project_id=vo.ProjectId(row["project_id"]),
            name=row["name"],
            is_active=row["is_active"],
            active_since=row["active_since"],
            active_until=row["active_until"],
            created_at=row["created_at"],
            created_by=vo.UserId(row["created_by"]),
            members=[],
        )
