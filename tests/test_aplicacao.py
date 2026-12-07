from decimal import Decimal

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from academia import services
from academia.dto import ExercicioCreate, PlanoCreate, PlanoUpdate, TreinoCreate, ItemTreinoBase
from academia.exceptions import ConflitoDados, RegistroNaoEncontrado, RegraNegocioViolada
from academia.repositories import get_connection


def test_crud_plano():
    plano = services.criar_plano(PlanoCreate(nome_plano="Plano teste CRUD", valor_mensal=Decimal("19.90"), duracao_meses=1))
    assert services.buscar_plano(plano.id_plano).nome_plano == "Plano teste CRUD"
    assert services.listar_planos({"nome_plano": "Plano teste CRUD"})[0].id_plano == plano.id_plano
    atualizado = services.atualizar_plano(plano.id_plano, PlanoUpdate(valor_mensal=Decimal("21.00")))
    assert atualizado.valor_mensal == Decimal("21.00")
    services.remover_plano(plano.id_plano)
    with pytest.raises(RegistroNaoEncontrado, match="não encontrado"):
        services.buscar_plano(plano.id_plano)


def test_validacao_e_traducao_de_unicidade():
    with pytest.raises(ValidationError):
        PlanoCreate(nome_plano="", valor_mensal=Decimal("10"), duracao_meses=1)
    original = services.buscar_exercicio(1)
    with pytest.raises(ConflitoDados, match="Já existe"):
        services.criar_exercicio(ExercicioCreate(nome_exercicio=original.nome_exercicio, grupo_muscular=original.grupo_muscular))


def test_operacao_transacional_desfaz_treino_e_itens_em_falha():
    with get_connection() as conn:
        antes_treinos = conn.execute("SELECT count(*) AS n FROM treino").fetchone()["n"]
        antes_itens = conn.execute("SELECT count(*) AS n FROM item_treino").fetchone()["n"]
        exercicio_id = conn.execute("SELECT id_exercicio FROM exercicio ORDER BY id_exercicio LIMIT 1").fetchone()["id_exercicio"]
    with pytest.raises(RegraNegocioViolada):
        services.criar_treino_completo(
            TreinoCreate(id_aluno=1, id_instrutor=1, objetivo="Treino que deve sofrer rollback"),
            [
                ItemTreinoBase(id_exercicio=exercicio_id, series=3, repeticoes=10, carga_kg=20, ordem=1),
                ItemTreinoBase(id_exercicio=999999, series=3, repeticoes=10, carga_kg=20, ordem=2),
            ],
        )
    with get_connection() as conn:
        depois_treinos = conn.execute("SELECT count(*) AS n FROM treino").fetchone()["n"]
        depois_itens = conn.execute("SELECT count(*) AS n FROM item_treino").fetchone()["n"]
    assert depois_treinos == antes_treinos
    assert depois_itens == antes_itens


def test_relatorio_com_juncao_externa_e_parametro():
    linhas = services.relatorio_instrutores_treinos(100)
    assert linhas
    assert {"nome", "total_treinos"} <= linhas[0].keys()
    assert all(row["total_treinos"] <= 100 for row in linhas)


def test_api_status_http_e_validacao():
    from academia.api import app

    client = TestClient(app)
    assert client.get("/planos/999999").status_code == 404
    assert client.post("/planos", json={"nome_plano": "", "valor_mensal": 0, "duracao_meses": 0}).status_code == 422
    response = client.post("/planos", json={"nome_plano": "Plano API teste", "valor_mensal": "35.50", "duracao_meses": 1})
    assert response.status_code == 201
    assert response.json()["id_plano"] > 0
    conflito = client.post("/planos", json={"nome_plano": "Plano API teste", "valor_mensal": "35.50", "duracao_meses": 1})
    assert conflito.status_code == 409
    assert "Já existe" in conflito.json()["detail"]
    assert client.delete(f"/planos/{response.json()['id_plano']}").status_code == 204
