from pathlib import Path

import psycopg
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[2]
SQL_DIR = ROOT / "sql"


def load_database_environment() -> None:
    load_dotenv()


def _run_script(script: str, *, recreate: bool = False) -> None:
    load_database_environment()
    with psycopg.connect("") as connection:
        if recreate:
            connection.execute(
                """
                DROP VIEW IF EXISTS vw_resumo_planos, vw_painel_alunos CASCADE;
                DROP TABLE IF EXISTS Item_Treino, Exercicio, Treino,
                    Avaliacao_Fisica, Instrutor, Aluno, Plano CASCADE;
                DROP TYPE IF EXISTS grupo_muscular CASCADE;
                """
            )
        connection.execute(script)


def create_schema(*, recreate: bool = False) -> None:
    schema = (SQL_DIR / "esquema.sql").read_text(encoding="utf-8")
    reports = (SQL_DIR / "relatorios.sql").read_text(encoding="utf-8")
    _run_script(f"{schema}\n{reports}", recreate=recreate)


def populate() -> None:
    script = (SQL_DIR / "dados_iniciais.sql").read_text(encoding="utf-8")
    _run_script(script)
