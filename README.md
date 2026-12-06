# sistema-academia-python
-- Trabalho Final da disciplina de Fundamentos de Banco de Dados  UFC-2026.2 --

## Preparação do banco

Copie `.env.example` para `.env` e defina uma senha em `PGPASSWORD`. A CLI
carrega essas configurações automaticamente. Suba o PostgreSQL e execute:

```sh
uv sync
docker compose up -d db
uv run academia banco criar
uv run academia banco povoar
```

`banco criar` executa todo o DDL em uma transação. Se tabelas ou o tipo do
esquema já existirem, o comando falha sem removê-los. Para recriar explicitamente
o esquema da academia, use `uv run academia banco criar --recriar`; isso apaga
as tabelas do projeto e os objetos dependentes delas.

`banco povoar` também é transacional e pode ser repetido para uma base já
povoada por esta carga. O carregamento de exemplos é opcional para a aplicação.

## CRUD da API

Inicie a API localmente com `uv run uvicorn academia.api:app --reload` ou pelo
Compose com `docker compose up -d`. A documentação interativa fica em
`http://localhost:8000/docs`.

As rotas `/planos`, `/alunos`, `/instrutores`, `/avaliacoes`, `/treinos`,
`/exercicios` e `/itens-treino` oferecem `POST` para criar, `GET` para listar,
`GET /{id}` para obter, `PATCH /{id}` para atualizar campos enviados e
`DELETE /{id}` para remover. As listas aceitam `limit` (1 a 100) e `offset`,
além de filtros pelos campos de cada entidade. Itens de treino são identificados
por `id_treino` e `id_exercicio` na rota. Criações retornam o registro e sua
chave; identificadores inexistentes retornam `404`.
