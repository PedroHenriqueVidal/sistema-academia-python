import argparse
import json

import psycopg

from academia import services
from academia.database import create_schema, populate
from academia.exceptions import ErroDominio


def _exibir_relatorio(relatorio: list[dict[str, object]]) -> None:
    if not relatorio:
        print("Nenhum resultado encontrado.")
        return
    print(json.dumps(relatorio, ensure_ascii=False, indent=2, default=str))


def main() -> None:
    parser = argparse.ArgumentParser(prog="academia")
    commands = parser.add_subparsers(dest="command", required=True)
    database = commands.add_parser("banco", help="operações de esquema e dados")
    database_commands = database.add_subparsers(dest="database_command", required=True)
    create = database_commands.add_parser("criar", help="cria tabelas e restrições")
    create.add_argument("--recriar", action="store_true", help="apaga o esquema da academia antes de criá-lo")
    database_commands.add_parser("povoar", help="insere os dados de exemplo")
    reports = commands.add_parser("relatorio", help="exibe relatórios da academia")
    report_commands = reports.add_subparsers(dest="report_command", required=True)
    report_commands.add_parser("resumo-planos", help="resumo de alunos e receita por plano")
    report_commands.add_parser("painel-alunos", help="painel consolidado dos alunos")
    instructor_report = report_commands.add_parser(
        "instrutores-treinos",
        help="instrutores com total de treinos até o limite informado",
    )
    instructor_report.add_argument("--max-treinos", type=int, required=True)
    report_commands.add_parser("alunos-avaliacoes", help="avaliações físicas por aluno")
    report_commands.add_parser(
        "divisao-grupos-musculares",
        help="alunos com treinos em todos os grupos musculares existentes",
    )
    report_commands.add_parser("volume-grupo-muscular", help="volume prescrito por grupo muscular")
    args = parser.parse_args()

    try:
        if args.command == "banco":
            if args.database_command == "criar":
                create_schema(recreate=args.recriar)
                print("Esquema e visões criados.")
            else:
                populate()
                print("Dados iniciais inseridos (registros existentes foram preservados).")
        else:
            if args.report_command == "resumo-planos":
                relatorio = services.relatorio_resumo_planos()
            elif args.report_command == "painel-alunos":
                relatorio = services.relatorio_painel_alunos()
            elif args.report_command == "instrutores-treinos":
                if args.max_treinos < 0:
                    parser.error("--max-treinos deve ser maior ou igual a zero")
                relatorio = services.relatorio_instrutores_treinos(args.max_treinos)
            elif args.report_command == "alunos-avaliacoes":
                relatorio = services.relatorio_alunos_avaliacoes()
            elif args.report_command == "divisao-grupos-musculares":
                relatorio = services.relatorio_divisao_grupos_musculares()
            else:
                relatorio = services.relatorio_volume_grupo_muscular()
            _exibir_relatorio(relatorio)
    except ErroDominio as error:
        parser.exit(1, f"Não foi possível concluir a operação: {error}\n")
    except psycopg.Error as error:
        parser.exit(1, f"Erro no banco: {error}\n")


if __name__ == "__main__":
    main()
