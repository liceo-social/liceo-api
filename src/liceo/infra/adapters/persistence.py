from dataclasses import dataclass
from typing import Any, List, Sequence
from liceo.labs.utils import singleton
from liceo.infra.domain.vo import DatabaseConfig
from sqlalchemy import (
    Connection as SAConnection,
    create_engine,
    text,
    bindparam,
    TextClause,
)
from liceo.labs.db.core import (
    Connection as LiceoConnection,
    ConnectionFactory as LiceoConnectionFactory,
)
from liceo.labs.db.core import ExecutionParams, Mapping
from liceo.infra.domain.error import I18Error


@dataclass
class PreparedQuery:
    sql: TextClause
    params: ExecutionParams


class SQLAlchemyConnection(LiceoConnection):
    def __init__(self, conn: SAConnection):
        self._conn = conn

    def sql_optimize(
        self, sql, params: ExecutionParams | None, orders: Mapping[str, bool] | None
    ) -> str:
        return self._sql_optimize_order_by(
            self._sql_optimize_params(sql, params), orders
        )

    def _sql_optimize_params(self, sql: str, params: ExecutionParams | None) -> str:
        if params is None:
            return sql

        keys = []
        lines = []

        if isinstance(params, Mapping):
            keys = params.keys()

        if isinstance(params, Sequence):
            if all([isinstance(param, Mapping) for param in params]):
                keys = set([x for p in params for x in p.keys()])
                # keys = set([x for x in [p.keys() for p in params]])

        sql_keys = [f":{k}" for k in keys]

        for line in sql.splitlines():
            if line.__contains__(":"):
                # if there's any parameter present
                if any([line.__contains__(k) for k in sql_keys]):
                    lines.append(line)
                # if not only if there're expressions like ::text[]
                elif line.__contains__("::"):
                    lines.append(line)
            else:
                lines.append(line)

        return "\n".join(lines)

    def _sql_optimize_order_by(
        self, sql: str, orders: Mapping[str, bool] | None
    ) -> str:
        if orders is None or len(orders) <= 0:
            return sql

        lines = []
        for line in sql.splitlines():
            if line.lower().__contains__("order by"):
                orders_str = ",".join(
                    [f"{k} {'ASC' if v else 'DESC'}" for k, v in orders.items()]
                )
                lines.append(f"ORDER BY {orders_str}")
            else:
                lines.append(line)

        return "\n".join(lines)

    def _sql_optimize_expand(self, sql: str, params: ExecutionParams | None) -> tuple:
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

    def _prepare_query(
        self,
        sql: str,
        params: ExecutionParams | None = None,
        order_by: Mapping[str, bool] | None = None,
        expand_params: bool = False,
        optimize_params: bool = True,
    ) -> PreparedQuery:
        final_params = params
        final_query = sql
        if optimize_params:
            final_query = self._sql_optimize_params(final_query, final_params)

        if order_by:
            final_query = self._sql_optimize_order_by(final_query, order_by)

        if expand_params:
            query, bind_params = self._sql_optimize_expand(final_query, params=params)
            return PreparedQuery(sql=query, params=bind_params)

        return PreparedQuery(sql=text(final_query), params=final_params)

    def one(
        self,
        sql: str,
        params: ExecutionParams | None = None,
        order_by: Mapping = {},
        expand_params: bool = False,
        optimize_params: bool = True,
    ) -> dict | None:
        prepared_query = self._prepare_query(
            sql=sql,
            params=params,
            order_by=order_by,
            expand_params=expand_params,
            optimize_params=optimize_params,
        )
        result = self._conn.execute(
            statement=prepared_query.sql, parameters=prepared_query.params
        )
        first_row = result.first()
        return dict(first_row._mapping) if first_row else None

    def as_bool(
        self,
        sql: str,
        params: ExecutionParams | None = None,
        order_by: Mapping = {},
        expand_params: bool = False,
        optimize_params: bool = True,
    ) -> bool:
        prepared_query = self._prepare_query(
            sql=sql,
            params=params,
            order_by=order_by,
            expand_params=expand_params,
            optimize_params=optimize_params,
        )
        return self._conn.execute(
            statement=prepared_query.sql, parameters=prepared_query.params
        ).scalar()

    def insert(
        self,
        sql: str,
        params: ExecutionParams | None = None,
        order_by: Mapping = {},
        expand_params: bool = False,
        optimize_params: bool = True,
    ) -> dict | None:
        return self.one(sql, params, order_by, expand_params, optimize_params)

    def all(
        self,
        sql: str,
        params: ExecutionParams | None = None,
        order_by: Mapping = {},
        expand_params: bool = False,
        optimize_params: bool = True,
    ) -> List[dict]:
        prepared_query = self._prepare_query(
            sql=sql,
            params=params,
            order_by=order_by,
            expand_params=expand_params,
            optimize_params=optimize_params,
        )
        result = self._conn.execute(
            statement=prepared_query.sql, parameters=prepared_query.params
        )
        return [dict(one._mapping) for one in result.fetchall() if one]

    def execute(
        self,
        sql: str,
        params: ExecutionParams | None = None,
        order_by: Mapping = {},
        expand_params: bool = False,
        optimize_params: bool = True,
    ) -> Any:
        prepared_query = self._prepare_query(
            sql=sql,
            params=params,
            order_by=order_by,
            expand_params=expand_params,
            optimize_params=optimize_params,
        )
        return self._conn.execute(
            statement=prepared_query.sql, parameters=prepared_query.params
        )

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
    def is_uniqueness_error(exc: Exception) -> bool:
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
