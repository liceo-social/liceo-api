from typing import Any, List, Sequence
from liceo.labs.utils import singleton
from liceo.infra.domain.vo import DatabaseConfig
from sqlalchemy import Connection as SAConnection, create_engine, text, bindparam
from sqlalchemy.exc import IntegrityError
from liceo.labs.db.core import (
    Connection as LiceoConnection,
    ConnectionFactory as LiceoConnectionFactory,
)
from liceo.labs.db.core import ExecutionParams, Mapping
from liceo.infra.domain.error import I18Error

class SQLAlchemyConnection(LiceoConnection):
    def __init__(self, conn: SAConnection):
        self._conn = conn

    def _prepare_query(self, sql: str, params: ExecutionParams | None) -> tuple:
        if params is None:
            return text(sql), None

        # MultiParams (Sequence Mappings), not expanding
        if isinstance(params, Sequence) and not isinstance(params, Mapping):
            return text(sql), params

        # SingleParams (Mapping), looking for lists
        query = text(sql)
        if isinstance(params, Mapping):
            for key, value in params.items():
                if isinstance(value, (list, tuple)):
                    query = query.bindparams(bindparam(key, expanding=True))
            return query, params

        # fallback
        return text(sql), params

    def one(self, sql: str, params: ExecutionParams | None = None) -> dict | None:
        result = self._conn.execute(statement=text(sql), parameters=params)
        first_row = result.first()
        return dict(first_row._mapping) if first_row else None

    def as_bool(self, sql: str, params: ExecutionParams | None = None) -> bool:
        query, final_params = self._prepare_query(sql, params)
        return self._conn.execute(statement=query, parameters=final_params).scalar()

    def insert(self, sql: str, params: ExecutionParams | None = None) -> dict | None:
        return self.one(sql, params)

    def all(self, sql: str, params: ExecutionParams | None = None) -> List[dict]:
        result = self._conn.execute(statement=text(sql), parameters=params)
        return [dict(one._mapping) for one in result.fetchall() if one]

    def execute(
        self,
        sql: str,
        params: ExecutionParams | None = None,
        expanded_params: ExecutionParams | None = None,
    ) -> Any:
        final_params = params
        final_query = text(sql)
        if expanded_params:
            query, bind_params = self._prepare_query(sql, expanded_params)
            final_params = self.join_params(params, bind_params)
            final_query = query

        return self._conn.execute(statement=final_query, parameters=final_params)

    def begin(self) -> None:
        self._conn.begin()

    def commit(self) -> None:
        self._conn.commit()

    def rollback(self) -> None:
        self._conn.rollback()

    def close(self) -> None:
        self._conn.close()

    def create_savepoint(self, name: str) -> None:
        self._conn.begin_nested()

    def rollback_to_savepoint(self, name: str) -> None:
        if self._conn.in_nested_transaction() and self._conn._nested_transaction:
            self._conn._nested_transaction.rollback()

    def release_savepoint(self, name: str) -> None:
        if self._conn.in_nested_transaction() and self._conn._nested_transaction:
            self._conn._nested_transaction.commit()


@singleton
class SQLAlchemyConnectionFactory(LiceoConnectionFactory):
    def __init__(self, database_config: DatabaseConfig):
        self._engine = create_engine(
            database_config.get_url(),
            pool_size=database_config.pool_size,
            pool_timeout=database_config.pool_timeout,
            max_overflow=database_config.max_overflow,
            pool_recycle=database_config.pool_recycle,
            pool_pre_ping=database_config.pool_pre_ping,
        )

    def create(self) -> LiceoConnection:
        return SQLAlchemyConnection(self._engine.connect())


class DBUtils:
    @staticmethod
    def is_uniqueness_error(exc: Exception)-> bool:
        # PostgreSQL (psycopg / psycopg2)
        if getattr(exc, "sqlstate", None) == "23505":
            return True

        # PostgreSQL (pg8000)
        if len(exc.args) > 0 and isinstance(exc.args[0], Mapping):
            if exc.args[0].get("C", None) == "23505":
                return True

        # SQLAlchemy IntegrityError wrapping a driver exception
        orig = getattr(exc, "orig", None)

        if orig is not None:
            return DBUtils.is_uniqueness_error(orig)

        # SQLite
        if getattr(exc, "sqlite_errorcode", None) in (2067, 1555):
            return True

        return False