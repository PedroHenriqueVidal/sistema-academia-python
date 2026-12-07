"""Interface de linha de comando para os serviços da academia."""

import argparse
import json
import sys
from typing import Any

import psycopg
from pydantic import ValidationError

from academia import services
from academia.database import create_schema, populate
from academia.dto import (
    AlunoCreate, AlunoUpdate, AvaliacaoFisicaCreate, AvaliacaoFisicaUpdate,
    ExercicioCreate, ExercicioUpdate, InstrutorCreate, InstrutorUpdate,
    ItemTreinoBase, ItemTreinoCreate, ItemTreinoUpdate, PlanoCreate,
    PlanoUpdate, TreinoCreate, TreinoUpdate,
)
from academia.exceptions import (
    ConflitoDados, ErroDominio, ErroIntegridadeBanco, RegistroNaoEncontrado,
    RegraNegocioViolada,
)

ENTIDADES: dict[str, tuple[Any, Any, Any, Any, Any, int]] = {
    "planos": (services.criar_plano, services.buscar_plano, services.listar_planos,
               services.atualizar_plano, services.remover_plano, 1),
    "alunos": (services.criar_aluno, services.buscar_aluno, services.listar_alunos,
               services.atualizar_aluno, services.remover_aluno, 1),
    "instrutores": (services.criar_instrutor, services.buscar_instrutor, services.listar_instrutores,
                    services.atualizar_instrutor, services.remover_instrutor, 1),
    "exercicios": (services.criar_exercicio, services.buscar_exercicio, services.listar_exercicios,
                   services.atualizar_exercicio, services.remover_exercicio, 1),
    "treinos": (services.criar_treino, services.buscar_treino, services.listar_treinos,
                services.atualizar_treino, services.remover_treino, 1),
    "avaliacoes": (services.criar_avaliacao_fisica, services.buscar_avaliacao_fisica,
                   services.listar_avaliacoes_fisicas, services.atualizar_avaliacao_fisica,
                   services.remover_avaliacao_fisica, 1),
    "itens-treino": (services.criar_item_treino, services.buscar_item_treino,
                     services.listar_itens_treino, services.atualizar_item_treino,
                     services.remover_item_treino, 2),
}
MODELOS: dict[str, tuple[Any, Any]] = {
    "planos": (PlanoCreate, PlanoUpdate), "alunos": (AlunoCreate, AlunoUpdate),
    "instrutores": (InstrutorCreate, InstrutorUpdate),
    "exercicios": (ExercicioCreate, ExercicioUpdate),
    "treinos": (TreinoCreate, TreinoUpdate),
    "avaliacoes": (AvaliacaoFisicaCreate, AvaliacaoFisicaUpdate),
    "itens-treino": (ItemTreinoCreate, ItemTreinoUpdate),
}
CODIGOS = {RegistroNaoEncontrado: 4, ConflitoDados: 5,
           RegraNegocioViolada: 6, ErroIntegridadeBanco: 7}


def _json(data: Any) -> None:
    def serializar(valor: Any) -> Any:
        if hasattr(valor, "model_dump"):
            return valor.model_dump(mode="json")
        if isinstance(valor, dict):
            return {chave: serializar(conteudo) for chave, conteudo in valor.items()}
        if isinstance(valor, (list, tuple)):
            return [serializar(item) for item in valor]
        return valor

    data = serializar(data)
    print(json.dumps(data, ensure_ascii=False, indent=2, default=str))


def _payload(value: str) -> dict[str, Any]:
    try:
        result = json.loads(value)
    except json.JSONDecodeError as error:
        raise argparse.ArgumentTypeError(f"JSON inválido: {error.msg}") from error
    if not isinstance(result, dict):
        raise argparse.ArgumentTypeError("Os dados devem ser um objeto JSON.")
    return result


def _lista_payload(value: str) -> list[dict[str, Any]]:
    try:
        result = json.loads(value)
    except json.JSONDecodeError as error:
        raise argparse.ArgumentTypeError(f"JSON inválido: {error.msg}") from error
    if not isinstance(result, list) or not all(isinstance(item, dict) for item in result):
        raise argparse.ArgumentTypeError("Os dados devem ser uma lista de objetos JSON.")
    return result


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="academia", description="Sistema de academia")
    commands = parser.add_subparsers(dest="command", required=True)
    database = commands.add_parser("banco", help="operações de esquema e dados")
    database_commands = database.add_subparsers(dest="database_command", required=True)
    create = database_commands.add_parser("criar", help="cria tabelas, restrições e visões")
    create.add_argument("--recriar", action="store_true")
    database_commands.add_parser("povoar", help="insere os dados de exemplo")

    crud = commands.add_parser("crud", help="operações de cadastro")
    crud_commands = crud.add_subparsers(dest="entity", required=True)
    for entity in ENTIDADES:
        entity_parser = crud_commands.add_parser(entity)
        actions = entity_parser.add_subparsers(dest="action", required=True)
        p = actions.add_parser("criar"); p.add_argument("--dados", type=_payload, required=True)
        key_count = ENTIDADES[entity][5]
        p = actions.add_parser("obter"); p.add_argument("ids", type=int, nargs=key_count, metavar="ID")
        p = actions.add_parser("listar"); p.add_argument("--filtros", type=_payload, default={}); p.add_argument("--limite", type=int, default=50); p.add_argument("--deslocamento", type=int, default=0)
        p = actions.add_parser("atualizar"); p.add_argument("ids", type=int, nargs=key_count, metavar="ID"); p.add_argument("--dados", type=_payload, required=True)
        p = actions.add_parser("remover"); p.add_argument("ids", type=int, nargs=key_count, metavar="ID")

    business = commands.add_parser("negocio", help="operações de negócio transacionais")
    business_commands = business.add_subparsers(dest="business_action", required=True)
    p = business_commands.add_parser("criar-treino")
    p.add_argument("--dados", type=_payload, required=True, help="JSON com treino e itens")
    p = business_commands.add_parser("alterar-plano-aluno"); p.add_argument("id_aluno", type=int); p.add_argument("id_plano", type=int)
    p = business_commands.add_parser("cadastrar-exercicios-lote")
    p.add_argument("--dados", type=_lista_payload, required=True, help="lista JSON de exercícios")

    reports = commands.add_parser("relatorio", help="relatórios da academia")
    report_commands = reports.add_subparsers(dest="report_command", required=True)
    for name, help_text in {
        "resumo-planos": "resumo de alunos e receita por plano", "painel-alunos": "painel consolidado dos alunos",
        "alunos-avaliacoes": "avaliações físicas por aluno", "divisao-grupos-musculares": "divisão por grupos musculares",
        "volume-grupo-muscular": "volume prescrito por grupo muscular",
    }.items(): report_commands.add_parser(name, help=help_text)
    p = report_commands.add_parser("instrutores-treinos"); p.add_argument("--max-treinos", type=int, required=True)
    return parser


def _executar(args: argparse.Namespace) -> None:
    if args.command == "banco":
        if args.database_command == "criar": create_schema(recreate=args.recriar); print("Esquema e visões criados.")
        else: populate(); print("Dados iniciais inseridos (registros existentes foram preservados).")
        return
    if args.command == "crud":
        create, get, list_, update, delete, _ = ENTIDADES[args.entity]
        if args.action == "criar": result = create(MODELOS[args.entity][0].model_validate(args.dados))
        elif args.action == "obter":
            result = get(args.ids[0]) if len(args.ids) == 1 else get(*args.ids)
        elif args.action == "listar": result = list_(args.filtros, limite=args.limite, deslocamento=args.deslocamento)
        elif args.action == "atualizar":
            update_model = MODELOS[args.entity][1]
            dados = update_model.model_validate(args.dados)
            result = update(args.ids[0], dados) if len(args.ids) == 1 else update(*args.ids, dados)
        else:
            delete(args.ids[0]) if len(args.ids) == 1 else delete(*args.ids)
            print("Registro removido."); return
        _json(result); return
    if args.command == "negocio":
        if args.business_action == "alterar-plano-aluno": result = services.alterar_plano_aluno(args.id_aluno, args.id_plano)
        elif args.business_action == "cadastrar-exercicios-lote":
            exercicios = [ExercicioCreate.model_validate(item) for item in args.dados]
            result = services.cadastrar_exercicios_em_lote(exercicios)
        else:
            data = args.dados
            treino = TreinoCreate.model_validate(data.get("treino", {}))
            itens = [ItemTreinoBase.model_validate(item) for item in data.get("itens", [])]
            result = services.criar_treino_completo(treino, itens)
        _json(result); return
    dispatch = {
        "resumo-planos": services.relatorio_resumo_planos,
        "painel-alunos": services.relatorio_painel_alunos,
        "instrutores-treinos": lambda: services.relatorio_instrutores_treinos(args.max_treinos),
        "alunos-avaliacoes": services.relatorio_alunos_avaliacoes,
        "divisao-grupos-musculares": services.relatorio_divisao_grupos_musculares,
        "volume-grupo-muscular": services.relatorio_volume_grupo_muscular,
    }
    _json(dispatch[args.report_command]())


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    try:
        _executar(args)
    except ErroDominio as error:
        code = next((status for cls, status in CODIGOS.items() if isinstance(error, cls)), 8)
        print(f"Erro: {error}", file=sys.stderr)
        raise SystemExit(code) from error
    except ValidationError as error:
        print(f"Dados inválidos: {error}", file=sys.stderr)
        raise SystemExit(3) from error
    except psycopg.Error as error:
        print(f"Erro no banco de dados: {error}", file=sys.stderr)
        raise SystemExit(9) from error


if __name__ == "__main__":
    main()
