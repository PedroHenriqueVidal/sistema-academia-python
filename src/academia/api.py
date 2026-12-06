from datetime import date
from decimal import Decimal
from typing import Any, Literal

import psycopg
from fastapi import FastAPI, HTTPException, Query, Request, Response
from pydantic import BaseModel, ConfigDict, Field, ValidationError

from academia.repositories import (
    Repository,
    alunos,
    avaliacoes,
    exercicios,
    instrutores,
    itens_treino,
    planos,
    treinos,
)


class InputModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class PlanoCreate(InputModel):
    nome_plano: str = Field(min_length=1, max_length=50)
    valor_mensal: Decimal = Field(gt=0, max_digits=10, decimal_places=2)
    duracao_meses: int = Field(gt=0)


class PlanoUpdate(InputModel):
    nome_plano: str | None = Field(default=None, min_length=1, max_length=50)
    valor_mensal: Decimal | None = Field(default=None, gt=0, max_digits=10, decimal_places=2)
    duracao_meses: int | None = Field(default=None, gt=0)


class PlanoFilter(InputModel):
    nome_plano: str | None = None


class AlunoCreate(InputModel):
    id_plano: int = Field(gt=0)
    nome: str = Field(min_length=1, max_length=100)
    cpf: str = Field(pattern=r"^[0-9]{11}$")
    email: str = Field(min_length=3, max_length=100)
    telefone: str = Field(min_length=1, max_length=15)
    data_nascimento: date


class AlunoUpdate(InputModel):
    id_plano: int | None = Field(default=None, gt=0)
    nome: str | None = Field(default=None, min_length=1, max_length=100)
    cpf: str | None = Field(default=None, pattern=r"^[0-9]{11}$")
    email: str | None = Field(default=None, min_length=3, max_length=100)
    telefone: str | None = Field(default=None, min_length=1, max_length=15)
    data_nascimento: date | None = None


class AlunoFilter(InputModel):
    id_plano: int | None = Field(default=None, gt=0)
    nome: str | None = None
    cpf: str | None = None
    email: str | None = None


class InstrutorCreate(InputModel):
    nome: str = Field(min_length=1, max_length=100)
    cref: str = Field(min_length=1, max_length=20)
    email: str = Field(min_length=3, max_length=100)
    telefone: str = Field(min_length=1, max_length=15)


class InstrutorUpdate(InputModel):
    nome: str | None = Field(default=None, min_length=1, max_length=100)
    cref: str | None = Field(default=None, min_length=1, max_length=20)
    email: str | None = Field(default=None, min_length=3, max_length=100)
    telefone: str | None = Field(default=None, min_length=1, max_length=15)


class InstrutorFilter(InputModel):
    nome: str | None = None
    cref: str | None = None
    email: str | None = None


class AvaliacaoCreate(InputModel):
    id_aluno: int = Field(gt=0)
    id_instrutor: int = Field(gt=0)
    data_avaliacao: date | None = None
    peso: Decimal = Field(gt=0, max_digits=5, decimal_places=2)
    altura: Decimal = Field(gt=0, max_digits=3, decimal_places=2)
    percentual_gordura: Decimal = Field(ge=0, le=100, max_digits=4, decimal_places=2)


class AvaliacaoUpdate(InputModel):
    id_aluno: int | None = Field(default=None, gt=0)
    id_instrutor: int | None = Field(default=None, gt=0)
    data_avaliacao: date | None = None
    peso: Decimal | None = Field(default=None, gt=0, max_digits=5, decimal_places=2)
    altura: Decimal | None = Field(default=None, gt=0, max_digits=3, decimal_places=2)
    percentual_gordura: Decimal | None = Field(default=None, ge=0, le=100, max_digits=4, decimal_places=2)


class AvaliacaoFilter(InputModel):
    id_aluno: int | None = Field(default=None, gt=0)
    id_instrutor: int | None = Field(default=None, gt=0)
    data_avaliacao: date | None = None


class TreinoCreate(InputModel):
    id_aluno: int = Field(gt=0)
    id_instrutor: int = Field(gt=0)
    objetivo: str = Field(min_length=1, max_length=100)
    data_criacao: date | None = None


class TreinoUpdate(InputModel):
    id_aluno: int | None = Field(default=None, gt=0)
    id_instrutor: int | None = Field(default=None, gt=0)
    objetivo: str | None = Field(default=None, min_length=1, max_length=100)
    data_criacao: date | None = None


class TreinoFilter(InputModel):
    id_aluno: int | None = Field(default=None, gt=0)
    id_instrutor: int | None = Field(default=None, gt=0)
    objetivo: str | None = None


GrupoMuscular = Literal[
    "Peito",
    "Pernas",
    "Costas",
    "Ombros",
    "Bíceps",
    "Tríceps",
    "Glúteos",
    "Abdômen",
]


class ExercicioCreate(InputModel):
    nome_exercicio: str = Field(min_length=1, max_length=100)
    grupo_muscular: GrupoMuscular


class ExercicioUpdate(InputModel):
    nome_exercicio: str | None = Field(default=None, min_length=1, max_length=100)
    grupo_muscular: GrupoMuscular | None = None


class ExercicioFilter(InputModel):
    nome_exercicio: str | None = None
    grupo_muscular: GrupoMuscular | None = None


class ItemTreinoCreate(InputModel):
    id_treino: int = Field(gt=0)
    id_exercicio: int = Field(gt=0)
    series: int = Field(gt=0)
    repeticoes: int = Field(gt=0)
    carga_kg: Decimal = Field(ge=0, max_digits=5, decimal_places=2)
    ordem: int = Field(gt=0)


class ItemTreinoUpdate(InputModel):
    series: int | None = Field(default=None, gt=0)
    repeticoes: int | None = Field(default=None, gt=0)
    carga_kg: Decimal | None = Field(default=None, ge=0, max_digits=5, decimal_places=2)
    ordem: int | None = Field(default=None, gt=0)


class ItemTreinoFilter(InputModel):
    id_treino: int | None = Field(default=None, gt=0)
    id_exercicio: int | None = Field(default=None, gt=0)


app = FastAPI(title="Sistema Academia")


@app.exception_handler(psycopg.IntegrityError)
async def handle_integrity_error(request: Request, error: psycopg.IntegrityError) -> Response:
    return Response(
        content='{"detail":"A operação viola uma restrição do banco de dados"}',
        status_code=409,
        media_type="application/json",
    )


def validate(model: type[InputModel], data: dict[str, Any]) -> InputModel:
    try:
        return model.model_validate(data)
    except ValidationError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error


def register_crud(
    path: str,
    label: str,
    repository: Repository,
    create_model: type[InputModel],
    update_model: type[InputModel],
    filter_model: type[InputModel],
    identifiers: tuple[str, ...] = ("item_id",),
) -> None:
    def list_items(
        request: Request,
        limit: int = Query(default=50, ge=1, le=100),
        offset: int = Query(default=0, ge=0),
    ) -> list[dict[str, Any]]:
        params = dict(request.query_params)
        params.pop("limit", None)
        params.pop("offset", None)
        filters = validate(filter_model, params).model_dump(exclude_unset=True, exclude_none=True)
        return repository.list(filters, limit=limit, offset=offset)

    def create_item(payload: dict[str, Any]) -> dict[str, Any]:
        data = validate(create_model, payload).model_dump(exclude_none=True)
        return repository.create(data)

    def get_by_key(key: int | tuple[int, ...]) -> dict[str, Any]:
        item = repository.get(key)
        if item is None:
            raise HTTPException(status_code=404, detail=f"{label} não encontrado")
        return item

    def update_by_key(key: int | tuple[int, ...], payload: dict[str, Any]) -> dict[str, Any]:
        data = validate(update_model, payload).model_dump(exclude_unset=True)
        item = repository.update(key, data)
        if item is None:
            raise HTTPException(status_code=404, detail=f"{label} não encontrado")
        return item

    def delete_by_key(key: int | tuple[int, ...]) -> Response:
        if not repository.delete(key):
            raise HTTPException(status_code=404, detail=f"{label} não encontrado")
        return Response(status_code=204)

    create_item.__annotations__["payload"] = create_model
    route_name = path.strip("/").replace("-", "_")
    app.add_api_route(path, list_items, methods=["GET"], name=f"listar_{route_name}")
    app.add_api_route(path, create_item, methods=["POST"], status_code=201, name=f"criar_{route_name}")

    if len(identifiers) == 1:
        def get_item(item_id: int) -> dict[str, Any]:
            return get_by_key(item_id)

        def update_item(item_id: int, payload: dict[str, Any]) -> dict[str, Any]:
            return update_by_key(item_id, payload)

        def delete_item(item_id: int) -> Response:
            return delete_by_key(item_id)

        update_item.__annotations__["payload"] = update_model
        item_path = f"{path}/{{item_id}}"
        app.add_api_route(item_path, get_item, methods=["GET"], name=f"obter_{route_name}")
        app.add_api_route(item_path, update_item, methods=["PATCH"], name=f"atualizar_{route_name}")
        app.add_api_route(item_path, delete_item, methods=["DELETE"], status_code=204, name=f"remover_{route_name}")
    else:
        def get_item(id_treino: int, id_exercicio: int) -> dict[str, Any]:
            return get_by_key((id_treino, id_exercicio))

        def update_item(id_treino: int, id_exercicio: int, payload: dict[str, Any]) -> dict[str, Any]:
            return update_by_key((id_treino, id_exercicio), payload)

        def delete_item(id_treino: int, id_exercicio: int) -> Response:
            return delete_by_key((id_treino, id_exercicio))

        update_item.__annotations__["payload"] = update_model
        item_path = f"{path}/{{id_treino}}/{{id_exercicio}}"
        app.add_api_route(item_path, get_item, methods=["GET"], name=f"obter_{route_name}")
        app.add_api_route(item_path, update_item, methods=["PATCH"], name=f"atualizar_{route_name}")
        app.add_api_route(item_path, delete_item, methods=["DELETE"], status_code=204, name=f"remover_{route_name}")


register_crud("/planos", "Plano", planos, PlanoCreate, PlanoUpdate, PlanoFilter)
register_crud("/alunos", "Aluno", alunos, AlunoCreate, AlunoUpdate, AlunoFilter)
register_crud(
    "/instrutores",
    "Instrutor",
    instrutores,
    InstrutorCreate,
    InstrutorUpdate,
    InstrutorFilter,
)
register_crud("/avaliacoes", "Avaliação física", avaliacoes, AvaliacaoCreate, AvaliacaoUpdate, AvaliacaoFilter)
register_crud("/treinos", "Treino", treinos, TreinoCreate, TreinoUpdate, TreinoFilter)
register_crud("/exercicios", "Exercício", exercicios, ExercicioCreate, ExercicioUpdate, ExercicioFilter)
register_crud(
    "/itens-treino",
    "Item de treino",
    itens_treino,
    ItemTreinoCreate,
    ItemTreinoUpdate,
    ItemTreinoFilter,
    ("id_treino", "id_exercicio"),
)
