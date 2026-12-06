from typing import Any

import psycopg
from pydantic import BaseModel, ValidationError

from academia.database import SQL_DIR
from academia.dto import (
    AlunoCreate,
    AlunoResponse,
    AlunoUpdate,
    AvaliacaoFisicaCreate,
    AvaliacaoFisicaResponse,
    AvaliacaoFisicaUpdate,
    ExercicioCreate,
    ExercicioResponse,
    ExercicioUpdate,
    InstrutorCreate,
    InstrutorResponse,
    InstrutorUpdate,
    ItemTreinoBase,
    ItemTreinoCreate,
    ItemTreinoResponse,
    ItemTreinoUpdate,
    PlanoCreate,
    PlanoResponse,
    PlanoUpdate,
    TreinoCreate,
    TreinoResponse,
    TreinoUpdate,
)
from academia.exceptions import (
    ErroDominio,
    RegistroNaoEncontrado,
    RegraNegocioViolada,
    traduzir_erro_psycopg,
)
from academia.repositories import (
    Repository,
    alunos,
    avaliacoes,
    exercicios,
    get_connection,
    instrutores,
    itens_treino,
    planos,
    treinos,
)


def _criar[InputModelT: BaseModel, ResponseModelT: BaseModel](
    repository: Repository,
    input_model: type[InputModelT],
    response_model: type[ResponseModelT],
    dados: InputModelT,
) -> ResponseModelT:
    payload = input_model.model_validate(dados).model_dump(exclude_none=True)
    try:
        with get_connection() as conn, conn.transaction():
            registro = repository.create(payload, conn=conn)
    except psycopg.Error as erro:
        raise traduzir_erro_psycopg(erro) from erro
    return response_model.model_validate(registro)


def _buscar[ResponseModelT: BaseModel](
    repository: Repository,
    response_model: type[ResponseModelT],
    chave: int | tuple[int, ...],
    nome: str,
) -> ResponseModelT:
    try:
        with get_connection() as conn, conn.transaction():
            registro = repository.get(chave, conn=conn)
    except psycopg.Error as erro:
        raise traduzir_erro_psycopg(erro) from erro
    if registro is None:
        raise RegistroNaoEncontrado(f"{nome} não encontrado.")
    return response_model.model_validate(registro)


def _listar[ResponseModelT: BaseModel](
    repository: Repository,
    response_model: type[ResponseModelT],
    filtros: dict[str, Any] | None,
    limite: int,
    deslocamento: int,
) -> list[ResponseModelT]:
    try:
        with get_connection() as conn, conn.transaction():
            registros = repository.list(
                filtros,
                limit=limite,
                offset=deslocamento,
                conn=conn,
            )
    except psycopg.Error as erro:
        raise traduzir_erro_psycopg(erro) from erro
    return [response_model.model_validate(registro) for registro in registros]


def _atualizar[InputModelT: BaseModel, ResponseModelT: BaseModel](
    repository: Repository,
    input_model: type[InputModelT],
    response_model: type[ResponseModelT],
    chave: int | tuple[int, ...],
    dados: InputModelT,
    nome: str,
) -> ResponseModelT:
    payload = input_model.model_validate(dados).model_dump(
        exclude_unset=True,
        exclude_none=True,
    )
    try:
        with get_connection() as conn, conn.transaction():
            registro = repository.update(chave, payload, conn=conn)
            if registro is None:
                raise RegistroNaoEncontrado(f"{nome} não encontrado.")
    except psycopg.Error as erro:
        raise traduzir_erro_psycopg(erro) from erro
    return response_model.model_validate(registro)


def _remover(repository: Repository, chave: int | tuple[int, ...], nome: str) -> None:
    try:
        with get_connection() as conn, conn.transaction():
            removido = repository.delete(chave, conn=conn)
            if not removido:
                raise RegistroNaoEncontrado(f"{nome} não encontrado.")
    except psycopg.Error as erro:
        raise traduzir_erro_psycopg(erro) from erro


def criar_plano(dados: PlanoCreate) -> PlanoResponse:
    return _criar(planos, PlanoCreate, PlanoResponse, dados)


def buscar_plano(id_plano: int) -> PlanoResponse:
    return _buscar(planos, PlanoResponse, id_plano, "Plano")


def listar_planos(
    filtros: dict[str, Any] | None = None,
    *,
    limite: int = 50,
    deslocamento: int = 0,
) -> list[PlanoResponse]:
    return _listar(planos, PlanoResponse, filtros, limite, deslocamento)


def atualizar_plano(id_plano: int, dados: PlanoUpdate) -> PlanoResponse:
    return _atualizar(planos, PlanoUpdate, PlanoResponse, id_plano, dados, "Plano")


def remover_plano(id_plano: int) -> None:
    _remover(planos, id_plano, "Plano")


def criar_aluno(dados: AlunoCreate) -> AlunoResponse:
    return _criar(alunos, AlunoCreate, AlunoResponse, dados)


def buscar_aluno(id_aluno: int) -> AlunoResponse:
    return _buscar(alunos, AlunoResponse, id_aluno, "Aluno")


def listar_alunos(
    filtros: dict[str, Any] | None = None,
    *,
    limite: int = 50,
    deslocamento: int = 0,
) -> list[AlunoResponse]:
    return _listar(alunos, AlunoResponse, filtros, limite, deslocamento)


def atualizar_aluno(id_aluno: int, dados: AlunoUpdate) -> AlunoResponse:
    return _atualizar(alunos, AlunoUpdate, AlunoResponse, id_aluno, dados, "Aluno")


def remover_aluno(id_aluno: int) -> None:
    _remover(alunos, id_aluno, "Aluno")


def criar_instrutor(dados: InstrutorCreate) -> InstrutorResponse:
    return _criar(instrutores, InstrutorCreate, InstrutorResponse, dados)


def buscar_instrutor(id_instrutor: int) -> InstrutorResponse:
    return _buscar(instrutores, InstrutorResponse, id_instrutor, "Instrutor")


def listar_instrutores(
    filtros: dict[str, Any] | None = None,
    *,
    limite: int = 50,
    deslocamento: int = 0,
) -> list[InstrutorResponse]:
    return _listar(instrutores, InstrutorResponse, filtros, limite, deslocamento)


def atualizar_instrutor(id_instrutor: int, dados: InstrutorUpdate) -> InstrutorResponse:
    return _atualizar(
        instrutores,
        InstrutorUpdate,
        InstrutorResponse,
        id_instrutor,
        dados,
        "Instrutor",
    )


def remover_instrutor(id_instrutor: int) -> None:
    _remover(instrutores, id_instrutor, "Instrutor")


def criar_avaliacao_fisica(dados: AvaliacaoFisicaCreate) -> AvaliacaoFisicaResponse:
    return _criar(avaliacoes, AvaliacaoFisicaCreate, AvaliacaoFisicaResponse, dados)


def buscar_avaliacao_fisica(id_avaliacao: int) -> AvaliacaoFisicaResponse:
    return _buscar(avaliacoes, AvaliacaoFisicaResponse, id_avaliacao, "Avaliação física")


def listar_avaliacoes_fisicas(
    filtros: dict[str, Any] | None = None,
    *,
    limite: int = 50,
    deslocamento: int = 0,
) -> list[AvaliacaoFisicaResponse]:
    return _listar(avaliacoes, AvaliacaoFisicaResponse, filtros, limite, deslocamento)


def atualizar_avaliacao_fisica(
    id_avaliacao: int,
    dados: AvaliacaoFisicaUpdate,
) -> AvaliacaoFisicaResponse:
    return _atualizar(
        avaliacoes,
        AvaliacaoFisicaUpdate,
        AvaliacaoFisicaResponse,
        id_avaliacao,
        dados,
        "Avaliação física",
    )


def remover_avaliacao_fisica(id_avaliacao: int) -> None:
    _remover(avaliacoes, id_avaliacao, "Avaliação física")


def criar_treino(dados: TreinoCreate) -> TreinoResponse:
    return _criar(treinos, TreinoCreate, TreinoResponse, dados)


def buscar_treino(id_treino: int) -> TreinoResponse:
    return _buscar(treinos, TreinoResponse, id_treino, "Treino")


def listar_treinos(
    filtros: dict[str, Any] | None = None,
    *,
    limite: int = 50,
    deslocamento: int = 0,
) -> list[TreinoResponse]:
    return _listar(treinos, TreinoResponse, filtros, limite, deslocamento)


def atualizar_treino(id_treino: int, dados: TreinoUpdate) -> TreinoResponse:
    return _atualizar(treinos, TreinoUpdate, TreinoResponse, id_treino, dados, "Treino")


def remover_treino(id_treino: int) -> None:
    _remover(treinos, id_treino, "Treino")


def criar_exercicio(dados: ExercicioCreate) -> ExercicioResponse:
    return _criar(exercicios, ExercicioCreate, ExercicioResponse, dados)


def buscar_exercicio(id_exercicio: int) -> ExercicioResponse:
    return _buscar(exercicios, ExercicioResponse, id_exercicio, "Exercício")


def listar_exercicios(
    filtros: dict[str, Any] | None = None,
    *,
    limite: int = 50,
    deslocamento: int = 0,
) -> list[ExercicioResponse]:
    return _listar(exercicios, ExercicioResponse, filtros, limite, deslocamento)


def atualizar_exercicio(id_exercicio: int, dados: ExercicioUpdate) -> ExercicioResponse:
    return _atualizar(
        exercicios,
        ExercicioUpdate,
        ExercicioResponse,
        id_exercicio,
        dados,
        "Exercício",
    )


def remover_exercicio(id_exercicio: int) -> None:
    _remover(exercicios, id_exercicio, "Exercício")


def criar_item_treino(dados: ItemTreinoCreate) -> ItemTreinoResponse:
    return _criar(itens_treino, ItemTreinoCreate, ItemTreinoResponse, dados)


def buscar_item_treino(id_treino: int, id_exercicio: int) -> ItemTreinoResponse:
    return _buscar(
        itens_treino,
        ItemTreinoResponse,
        (id_treino, id_exercicio),
        "Item de treino",
    )


def listar_itens_treino(
    filtros: dict[str, Any] | None = None,
    *,
    limite: int = 50,
    deslocamento: int = 0,
) -> list[ItemTreinoResponse]:
    return _listar(itens_treino, ItemTreinoResponse, filtros, limite, deslocamento)


def atualizar_item_treino(
    id_treino: int,
    id_exercicio: int,
    dados: ItemTreinoUpdate,
) -> ItemTreinoResponse:
    return _atualizar(
        itens_treino,
        ItemTreinoUpdate,
        ItemTreinoResponse,
        (id_treino, id_exercicio),
        dados,
        "Item de treino",
    )


def remover_item_treino(id_treino: int, id_exercicio: int) -> None:
    _remover(itens_treino, (id_treino, id_exercicio), "Item de treino")


def criar_treino_completo(
    dados_treino: TreinoCreate,
    itens: list[ItemTreinoBase],
) -> dict[str, Any]:
    treino_validado = TreinoCreate.model_validate(dados_treino)
    itens_validados = [ItemTreinoBase.model_validate(item) for item in itens]
    if not itens_validados:
        raise RegraNegocioViolada("O treino deve conter ao menos um exercício.")

    exercicios_ids = [item.id_exercicio for item in itens_validados]
    ordens = [item.ordem for item in itens_validados]
    if len(exercicios_ids) != len(set(exercicios_ids)):
        raise RegraNegocioViolada("O treino não pode conter exercícios duplicados.")
    if len(ordens) != len(set(ordens)):
        raise RegraNegocioViolada("A ordem dos exercícios não pode se repetir no treino.")

    try:
        with get_connection() as conn, conn.transaction():
            treino = treinos.create(
                treino_validado.model_dump(exclude_none=True),
                conn=conn,
            )
            itens_criados = [
                itens_treino.create(
                    {
                        "id_treino": treino["id_treino"],
                        **item.model_dump(),
                    },
                    conn=conn,
                )
                for item in itens_validados
            ]
    except psycopg.Error as erro:
        raise traduzir_erro_psycopg(erro) from erro

    return {
        "treino": TreinoResponse.model_validate(treino),
        "itens": [ItemTreinoResponse.model_validate(item) for item in itens_criados],
    }


def alterar_plano_aluno(id_aluno: int, id_novo_plano: int) -> AlunoResponse:
    try:
        with get_connection() as conn, conn.transaction():
            aluno = conn.execute(
                "SELECT id_aluno, id_plano FROM aluno WHERE id_aluno = %s FOR UPDATE",
                (id_aluno,),
            ).fetchone()
            if aluno is None:
                raise RegistroNaoEncontrado(f"Aluno {id_aluno} não encontrado.")

            plano = conn.execute(
                "SELECT id_plano FROM plano WHERE id_plano = %s",
                (id_novo_plano,),
            ).fetchone()
            if plano is None:
                raise RegistroNaoEncontrado(f"Plano {id_novo_plano} não encontrado.")

            if aluno["id_plano"] == id_novo_plano:
                raise RegraNegocioViolada("O aluno já está vinculado a esse plano.")

            aluno_atualizado = alunos.update(
                id_aluno,
                {"id_plano": id_novo_plano},
                conn=conn,
            )
            if aluno_atualizado is None:
                raise RegistroNaoEncontrado(f"Aluno {id_aluno} não encontrado.")
    except psycopg.Error as erro:
        raise traduzir_erro_psycopg(erro) from erro
    return AlunoResponse.model_validate(aluno_atualizado)


def cadastrar_exercicios_em_lote(exercicios_lista: list[ExercicioCreate]) -> dict[str, Any]:
    criados: list[ExercicioResponse] = []
    erros: list[ErroDominio] = []

    try:
        with get_connection() as conn, conn.transaction():
            for exercicio in exercicios_lista:
                try:
                    with conn.transaction():
                        dados_validos = ExercicioCreate.model_validate(exercicio)
                        registro = exercicios.create(
                            dados_validos.model_dump(),
                            conn=conn,
                        )
                        exercicio_criado = ExercicioResponse.model_validate(registro)
                except ValidationError as erro:
                    erros.append(
                        RegraNegocioViolada(
                            f"Dados inválidos para exercício: {erro}"
                        )
                    )
                except psycopg.Error as erro:
                    erros.append(traduzir_erro_psycopg(erro))
                else:
                    criados.append(exercicio_criado)
    except psycopg.Error as erro:
        raise traduzir_erro_psycopg(erro) from erro

    return {"criados": criados, "erros": erros}


def _consultar_relatorio(
    consulta: str,
    parametros: dict[str, Any] | None = None,
) -> list[dict[str, Any]]:
    try:
        with get_connection() as conn, conn.transaction():
            return conn.execute(consulta, parametros).fetchall()
    except psycopg.Error as erro:
        raise traduzir_erro_psycopg(erro) from erro


def _consultar_arquivo_relatorio(
    nome_arquivo: str,
    parametros: dict[str, Any] | None = None,
) -> list[dict[str, Any]]:
    consulta = (SQL_DIR / "consultas" / nome_arquivo).read_text(encoding="utf-8")
    return _consultar_relatorio(consulta, parametros)


def relatorio_resumo_planos() -> list[dict[str, Any]]:
    return _consultar_relatorio(
        "SELECT * FROM vw_resumo_planos ORDER BY id_plano"
    )


def relatorio_painel_alunos() -> list[dict[str, Any]]:
    return _consultar_relatorio(
        "SELECT * FROM vw_painel_alunos ORDER BY id_aluno"
    )


def relatorio_instrutores_treinos(max_treinos: int) -> list[dict[str, Any]]:
    return _consultar_arquivo_relatorio(
        "rel_instrutores_treinos.sql",
        {"max_treinos": max_treinos},
    )


def relatorio_alunos_avaliacoes() -> list[dict[str, Any]]:
    return _consultar_arquivo_relatorio("rel_alunos_avaliacoes.sql")


def relatorio_divisao_grupos_musculares() -> list[dict[str, Any]]:
    return _consultar_arquivo_relatorio("rel_divisao_grupos_musculares.sql")


def relatorio_volume_grupo_muscular() -> list[dict[str, Any]]:
    return _consultar_arquivo_relatorio("rel_volume_grupo_muscular.sql")
