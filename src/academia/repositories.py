from contextlib import nullcontext
from typing import Any

import psycopg
from psycopg import sql
from psycopg.rows import dict_row

from academia.database import load_database_environment


def get_connection() -> psycopg.Connection[Any]:
    load_database_environment()
    return psycopg.connect("", row_factory=dict_row)


class Repository:
    def __init__(
        self,
        table: str,
        identifiers: tuple[str, ...],
        fields: set[str],
        filters: set[str],
    ) -> None:
        self.table = table
        self.identifiers = identifiers
        self.fields = fields
        self.filters = filters

    def _connect(self) -> psycopg.Connection[Any]:
        return get_connection()

    def _check_fields(self, data: dict[str, Any], allowed: set[str]) -> None:
        unknown = data.keys() - allowed
        if unknown:
            raise ValueError(f"Campos desconhecidos: {', '.join(sorted(unknown))}")

    def _value_placeholder(self, field: str) -> sql.Composable:
        if field == "grupo_muscular":
            return sql.SQL("%s::grupo_muscular")
        return sql.Placeholder()

    def _key_where(self, key: int | tuple[int, ...]) -> tuple[sql.Composable, list[int]]:
        values = key if isinstance(key, tuple) else (key,)
        if len(values) != len(self.identifiers):
            raise ValueError("A quantidade de valores da chave está incorreta")
        clauses = [
            sql.SQL("{} = {}").format(sql.Identifier(field), sql.Placeholder())
            for field in self.identifiers
        ]
        return sql.SQL(" AND ").join(clauses), list(values)

    def create(
        self,
        data: dict[str, Any],
        conn: psycopg.Connection[Any] | None = None,
    ) -> dict[str, Any]:
        self._check_fields(data, self.fields)
        if not data:
            raise ValueError("Informe ao menos um campo")
        columns = list(data)
        statement = sql.SQL("INSERT INTO {} ({}) VALUES ({}) RETURNING *").format(
            sql.Identifier(self.table),
            sql.SQL(", ").join(map(sql.Identifier, columns)),
            sql.SQL(", ").join(self._value_placeholder(field) for field in columns),
        )
        with nullcontext(conn) if conn is not None else self._connect() as connection:
            return connection.execute(statement, list(data.values())).fetchone()

    def get(
        self,
        key: int | tuple[int, ...],
        conn: psycopg.Connection[Any] | None = None,
    ) -> dict[str, Any] | None:
        where, values = self._key_where(key)
        statement = sql.SQL("SELECT * FROM {} WHERE {}").format(sql.Identifier(self.table), where)
        with nullcontext(conn) if conn is not None else self._connect() as connection:
            return connection.execute(statement, values).fetchone()

    def list(
        self,
        filters: dict[str, Any] | None = None,
        *,
        limit: int = 50,
        offset: int = 0,
        conn: psycopg.Connection[Any] | None = None,
    ) -> list[dict[str, Any]]:
        filters = filters or {}
        self._check_fields(filters, self.filters)
        if not 1 <= limit <= 100:
            raise ValueError("limit deve estar entre 1 e 100")
        if offset < 0:
            raise ValueError("offset não pode ser negativo")
        conditions = [
            sql.SQL("{} = {}").format(sql.Identifier(field), self._value_placeholder(field))
            for field in filters
        ]
        where = sql.SQL(" WHERE ") + sql.SQL(" AND ").join(conditions) if conditions else sql.SQL("")
        statement = sql.SQL("SELECT * FROM {}{}").format(sql.Identifier(self.table), where)
        order = sql.SQL(", ").join(map(sql.Identifier, self.identifiers))
        statement += sql.SQL(" ORDER BY {} LIMIT %s OFFSET %s").format(order)
        parameters = [*filters.values(), limit, offset]
        with nullcontext(conn) if conn is not None else self._connect() as connection:
            return connection.execute(statement, parameters).fetchall()

    def update(
        self,
        key: int | tuple[int, ...],
        changes: dict[str, Any],
        conn: psycopg.Connection[Any] | None = None,
    ) -> dict[str, Any] | None:
        self._check_fields(changes, self.fields)
        if not changes:
            return self.get(key, conn=conn)
        where, key_values = self._key_where(key)
        assignments = sql.SQL(", ").join(
            sql.SQL("{} = {}").format(sql.Identifier(field), self._value_placeholder(field))
            for field in changes
        )
        statement = sql.SQL("UPDATE {} SET {} WHERE {} RETURNING *").format(
            sql.Identifier(self.table), assignments, where
        )
        with nullcontext(conn) if conn is not None else self._connect() as connection:
            return connection.execute(statement, [*changes.values(), *key_values]).fetchone()

    def delete(
        self,
        key: int | tuple[int, ...],
        conn: psycopg.Connection[Any] | None = None,
    ) -> bool:
        where, values = self._key_where(key)
        returning = sql.SQL(", ").join(map(sql.Identifier, self.identifiers))
        statement = sql.SQL("DELETE FROM {} WHERE {} RETURNING {}").format(
            sql.Identifier(self.table), where, returning
        )
        with nullcontext(conn) if conn is not None else self._connect() as connection:
            return connection.execute(statement, values).fetchone() is not None


planos = Repository(
    "plano",
    ("id_plano",),
    {"nome_plano", "valor_mensal", "duracao_meses"},
    {"nome_plano"},
)
alunos = Repository(
    "aluno",
    ("id_aluno",),
    {"id_plano", "nome", "cpf", "email", "telefone", "data_nascimento"},
    {"id_plano", "nome", "cpf", "email"},
)
instrutores = Repository(
    "instrutor",
    ("id_instrutor",),
    {"nome", "cref", "email", "telefone"},
    {"nome", "cref", "email"},
)
avaliacoes = Repository(
    "avaliacao_fisica",
    ("id_avaliacao",),
    {"id_aluno", "id_instrutor", "data_avaliacao", "peso", "altura", "percentual_gordura"},
    {"id_aluno", "id_instrutor", "data_avaliacao"},
)
treinos = Repository(
    "treino",
    ("id_treino",),
    {"id_aluno", "id_instrutor", "objetivo", "data_criacao"},
    {"id_aluno", "id_instrutor", "objetivo"},
)
exercicios = Repository(
    "exercicio",
    ("id_exercicio",),
    {"nome_exercicio", "grupo_muscular"},
    {"nome_exercicio", "grupo_muscular"},
)
itens_treino = Repository(
    "item_treino",
    ("id_treino", "id_exercicio"),
    {"id_treino", "id_exercicio", "series", "repeticoes", "carga_kg", "ordem"},
    {"id_treino", "id_exercicio"},
)
