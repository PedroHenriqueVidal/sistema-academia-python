import os

import psycopg
import pytest
from psycopg.conninfo import conninfo_to_dict


@pytest.fixture(scope="session", autouse=True)
def banco_de_testes():
    """Use somente uma base descartável configurada em TEST_DATABASE_URL."""
    dsn = os.getenv("TEST_DATABASE_URL")
    if not dsn:
        pytest.skip("Defina TEST_DATABASE_URL para executar testes com PostgreSQL real.")
    configuracao = conninfo_to_dict(dsn)
    for key in ("host", "port", "dbname", "user", "password", "sslmode"):
        variavel = {"host": "PGHOST", "port": "PGPORT", "dbname": "PGDATABASE",
                    "user": "PGUSER", "password": "PGPASSWORD", "sslmode": "PGSSLMODE"}[key]
        if key in configuracao:
            os.environ[variavel] = str(configuracao[key])
    from academia.database import create_schema, populate

    try:
        create_schema(recreate=True)
        populate()
    except psycopg.Error as error:
        pytest.fail(f"Não foi possível preparar o PostgreSQL de testes: {error}")
    yield
