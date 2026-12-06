# sistema-academia-python
-- Trabalho Final da disciplina de Fundamentos de Banco de Dados  UFC-2026.2 --

## Preparação do banco

Copie `.env.example` para `.env` e defina uma senha em `PGPASSWORD`. A CLI
carrega essas configurações automaticamente. Suba o PostgreSQL e execute:

```sh
uv sync
docker compose up -d db
uv run academia banco criar
uv run academia banco povoar  # opcional: carrega dados de exemplo
```

`banco criar` executa todo o DDL em uma transação. Se tabelas ou o tipo do
esquema já existirem, o comando falha sem removê-los. Para recriar explicitamente
o esquema da academia, use `uv run academia banco criar --recriar`; isso apaga
as tabelas do projeto e os objetos dependentes delas.

`banco povoar` também é transacional e pode ser repetido para uma base já
povoada por esta carga. O carregamento de exemplos é opcional para a aplicação.
