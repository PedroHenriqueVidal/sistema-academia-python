import argparse

import psycopg

from academia.database import create_schema, populate


def main() -> None:
    parser = argparse.ArgumentParser(prog="academia")
    commands = parser.add_subparsers(dest="command", required=True)
    database = commands.add_parser("banco", help="operações de esquema e dados")
    database_commands = database.add_subparsers(dest="database_command", required=True)
    create = database_commands.add_parser("criar", help="cria tabelas e restrições")
    create.add_argument("--recriar", action="store_true", help="apaga o esquema da academia antes de criá-lo")
    database_commands.add_parser("povoar", help="insere os dados de exemplo")
    args = parser.parse_args()

    try:
        if args.database_command == "criar":
            create_schema(recreate=args.recriar)
            print("Esquema criado.")
        else:
            populate()
            print("Dados iniciais inseridos (registros existentes foram preservados).")
    except psycopg.Error as error:
        parser.exit(1, f"Erro no banco: {error}\n")


if __name__ == "__main__":
    main()
