from datetime import date
from typing import Any

from fastapi import FastAPI, HTTPException, Query, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field, ValidationError

from academia import services
from academia.dto import (
    AlunoCreate,
    AlunoUpdate,
    ExercicioCreate,
    ExercicioUpdate,
    GrupoMuscular,
    InstrutorCreate,
    InstrutorUpdate,
    ItemTreinoBase,
    ItemTreinoCreate,
    ItemTreinoUpdate,
    PlanoCreate,
    PlanoUpdate,
    TreinoCreate,
    TreinoUpdate,
)
from academia.dto import (
    AvaliacaoFisicaCreate as AvaliacaoCreate,
)
from academia.dto import (
    AvaliacaoFisicaUpdate as AvaliacaoUpdate,
)
from academia.exceptions import (
    ConflitoDados,
    ErroIntegridadeBanco,
    RegistroNaoEncontrado,
    RegraNegocioViolada,
)


class InputModel(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class PlanoFilter(InputModel):
    nome_plano: str | None = None


class AlunoFilter(InputModel):
    id_plano: int | None = Field(default=None, gt=0)
    nome: str | None = None
    cpf: str | None = None
    email: str | None = None


class InstrutorFilter(InputModel):
    nome: str | None = None
    cref: str | None = None
    email: str | None = None


class AvaliacaoFilter(InputModel):
    id_aluno: int | None = Field(default=None, gt=0)
    id_instrutor: int | None = Field(default=None, gt=0)
    data_avaliacao: date | None = None


class TreinoFilter(InputModel):
    id_aluno: int | None = Field(default=None, gt=0)
    id_instrutor: int | None = Field(default=None, gt=0)
    objetivo: str | None = None


class ExercicioFilter(InputModel):
    nome_exercicio: str | None = None
    grupo_muscular: GrupoMuscular | None = None


class ItemTreinoFilter(InputModel):
    id_treino: int | None = Field(default=None, gt=0)
    id_exercicio: int | None = Field(default=None, gt=0)


class TreinoCompletoInput(InputModel):
    treino: TreinoCreate
    itens: list[ItemTreinoBase]


app = FastAPI(title="Sistema Academia")


@app.exception_handler(RequestValidationError)
async def handle_request_validation(_request: Request, error: RequestValidationError) -> JSONResponse:
    campos = ", ".join(".".join(str(part) for part in item["loc"][1:]) for item in error.errors())
    return JSONResponse(status_code=422, content={"detail": f"Dados inválidos ou ausentes. Verifique os campos: {campos}."})


@app.exception_handler(RegistroNaoEncontrado)
async def handle_not_found(_request: Request, error: RegistroNaoEncontrado) -> JSONResponse:
    return JSONResponse(status_code=404, content={"detail": str(error)})


@app.exception_handler(ConflitoDados)
async def handle_conflict(_request: Request, error: ConflitoDados) -> JSONResponse:
    return JSONResponse(status_code=409, content={"detail": str(error)})


@app.exception_handler(RegraNegocioViolada)
async def handle_business_rule(_request: Request, error: RegraNegocioViolada) -> JSONResponse:
    return JSONResponse(status_code=422, content={"detail": str(error)})


@app.exception_handler(ErroIntegridadeBanco)
async def handle_database_integrity(_request: Request, error: ErroIntegridadeBanco) -> JSONResponse:
    return JSONResponse(status_code=500, content={"detail": str(error)})


def validate(model: type[BaseModel], data: dict[str, Any]) -> BaseModel:
    try:
        return model.model_validate(data)
    except ValidationError as error:
        campos = ", ".join(".".join(str(part) for part in item["loc"]) for item in error.errors())
        raise HTTPException(
            status_code=422,
            detail=f"Dados inválidos. Verifique os campos: {campos}.",
        ) from error


def register_crud(
    path: str,
    create_service: Any,
    get_service: Any,
    list_service: Any,
    update_service: Any,
    delete_service: Any,
    create_model: type[BaseModel],
    update_model: type[BaseModel],
    filter_model: type[BaseModel],
    identifiers: tuple[str, ...] = ("item_id",),
) -> None:
    def list_items(
        request: Request,
        limit: int = Query(default=50, ge=1, le=100),
        offset: int = Query(default=0, ge=0),
    ) -> Any:
        params = dict(request.query_params)
        params.pop("limit", None)
        params.pop("offset", None)
        filters = validate(filter_model, params).model_dump(exclude_unset=True, exclude_none=True)
        return list_service(filters, limite=limit, deslocamento=offset)

    def create_item(payload: dict[str, Any]) -> Any:
        return create_service(validate(create_model, payload))

    def update_by_key(key: int | tuple[int, ...], payload: dict[str, Any]) -> Any:
        data = validate(update_model, payload)
        if isinstance(key, tuple):
            return update_service(*key, data)
        return update_service(key, data)

    def delete_by_key(key: int | tuple[int, ...]) -> Response:
        if isinstance(key, tuple):
            delete_service(*key)
        else:
            delete_service(key)
        return Response(status_code=204)

    create_item.__annotations__["payload"] = create_model
    route_name = path.strip("/").replace("-", "_")
    app.add_api_route(path, list_items, methods=["GET"], name=f"listar_{route_name}")
    app.add_api_route(path, create_item, methods=["POST"], status_code=201, name=f"criar_{route_name}")

    if len(identifiers) == 1:
        def get_item(item_id: int) -> Any:
            return get_service(item_id)

        def update_item(item_id: int, payload: dict[str, Any]) -> Any:
            return update_by_key(item_id, payload)

        def delete_item(item_id: int) -> Response:
            return delete_by_key(item_id)

        update_item.__annotations__["payload"] = update_model
        item_path = f"{path}/{{item_id}}"
        app.add_api_route(item_path, get_item, methods=["GET"], name=f"obter_{route_name}")
        app.add_api_route(item_path, update_item, methods=["PATCH"], name=f"atualizar_{route_name}")
        app.add_api_route(item_path, delete_item, methods=["DELETE"], status_code=204, name=f"remover_{route_name}")
    else:
        def get_item(id_treino: int, id_exercicio: int) -> Any:
            return get_service(id_treino, id_exercicio)

        def update_item(id_treino: int, id_exercicio: int, payload: dict[str, Any]) -> Any:
            return update_by_key((id_treino, id_exercicio), payload)

        def delete_item(id_treino: int, id_exercicio: int) -> Response:
            return delete_by_key((id_treino, id_exercicio))

        update_item.__annotations__["payload"] = update_model
        item_path = f"{path}/{{id_treino}}/{{id_exercicio}}"
        app.add_api_route(item_path, get_item, methods=["GET"], name=f"obter_{route_name}")
        app.add_api_route(item_path, update_item, methods=["PATCH"], name=f"atualizar_{route_name}")
        app.add_api_route(item_path, delete_item, methods=["DELETE"], status_code=204, name=f"remover_{route_name}")


register_crud(
    "/planos",
    services.criar_plano, services.buscar_plano, services.listar_planos,
    services.atualizar_plano, services.remover_plano,
    PlanoCreate, PlanoUpdate, PlanoFilter,
)
register_crud(
    "/alunos",
    services.criar_aluno, services.buscar_aluno, services.listar_alunos,
    services.atualizar_aluno, services.remover_aluno,
    AlunoCreate, AlunoUpdate, AlunoFilter,
)
register_crud(
    "/instrutores",
    services.criar_instrutor, services.buscar_instrutor, services.listar_instrutores,
    services.atualizar_instrutor, services.remover_instrutor,
    InstrutorCreate, InstrutorUpdate, InstrutorFilter,
)
register_crud(
    "/avaliacoes",
    services.criar_avaliacao_fisica, services.buscar_avaliacao_fisica, services.listar_avaliacoes_fisicas,
    services.atualizar_avaliacao_fisica, services.remover_avaliacao_fisica,
    AvaliacaoCreate, AvaliacaoUpdate, AvaliacaoFilter,
)
register_crud(
    "/treinos",
    services.criar_treino, services.buscar_treino, services.listar_treinos,
    services.atualizar_treino, services.remover_treino,
    TreinoCreate, TreinoUpdate, TreinoFilter,
)
register_crud(
    "/exercicios",
    services.criar_exercicio, services.buscar_exercicio, services.listar_exercicios,
    services.atualizar_exercicio, services.remover_exercicio,
    ExercicioCreate, ExercicioUpdate, ExercicioFilter,
)
register_crud(
    "/itens-treino",
    services.criar_item_treino, services.buscar_item_treino, services.listar_itens_treino,
    services.atualizar_item_treino, services.remover_item_treino,
    ItemTreinoCreate, ItemTreinoUpdate, ItemTreinoFilter,
    ("id_treino", "id_exercicio"),
)


@app.get("/relatorios/resumo-planos", name="relatorio_resumo_planos")
def report_resumo_planos() -> Any:
    return services.relatorio_resumo_planos()


@app.get("/relatorios/painel-alunos", name="relatorio_painel_alunos")
def report_painel_alunos() -> Any:
    return services.relatorio_painel_alunos()


@app.get("/relatorios/instrutores-treinos", name="relatorio_instrutores_treinos")
def report_instrutores_treinos(max_treinos: int = Query(ge=0)) -> Any:
    return services.relatorio_instrutores_treinos(max_treinos)


@app.get("/relatorios/alunos-avaliacoes", name="relatorio_alunos_avaliacoes")
def report_alunos_avaliacoes() -> Any:
    return services.relatorio_alunos_avaliacoes()


@app.get("/relatorios/divisao-grupos-musculares", name="relatorio_divisao_grupos_musculares")
def report_divisao_grupos_musculares() -> Any:
    return services.relatorio_divisao_grupos_musculares()


@app.get("/relatorios/volume-grupo-muscular", name="relatorio_volume_grupo_muscular")
def report_volume_grupo_muscular() -> Any:
    return services.relatorio_volume_grupo_muscular()


@app.post("/negocio/treinos-completos", status_code=201, name="criar_treino_completo")
def create_complete_workout(payload: TreinoCompletoInput) -> Any:
    return services.criar_treino_completo(payload.treino, payload.itens)


@app.patch("/alunos/{id_aluno}/plano", name="alterar_plano_aluno")
def change_student_plan(id_aluno: int, id_plano: int = Query(gt=0)) -> Any:
    return services.alterar_plano_aluno(id_aluno, id_plano)


@app.post("/negocio/exercicios-lote", name="cadastrar_exercicios_em_lote")
def create_exercises_batch(payload: list[ExercicioCreate]) -> Any:
    resultado = services.cadastrar_exercicios_em_lote(payload)
    return {
        "criados": [item.model_dump(mode="json") for item in resultado["criados"]],
        "erros": [str(item) for item in resultado["erros"]],
    }
