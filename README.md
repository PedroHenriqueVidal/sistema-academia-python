# Sistema de academia — Trabalho Prático 3

Aplicação Python para o domínio de academia do TP2. A API FastAPI e a CLI `argparse` chamam os mesmos serviços, que usam SQL explícito com Psycopg 3, transações controladas pela aplicação e modelos Pydantic. Não há ORM.

## Requisitos e instalação

É necessário Python 3.12 ou superior, [uv](https://docs.astral.sh/uv/) e um PostgreSQL acessível. Copie `.env.example` para `.env` e configure `PGHOST`, `PGPORT`, `PGDATABASE`, `PGUSER` e `PGPASSWORD`. Não versione nem compartilhe o `.env`.

```sh
uv sync --locked
cp .env.example .env
# edite .env e informe a senha do seu PostgreSQL
```

As mesmas variáveis funcionam para PostgreSQL local, remoto ou no Docker. `APP_MODULE` seleciona o módulo ASGI e, por padrão, aponta para `academia.api:app`.

## Criar e povoar o banco

```sh
uv run academia banco criar
uv run academia banco povoar
```

A criação reúne tabelas, restrições, tipo e visões em uma transação e falha se os objetos já existirem. Para apagar e recriar explicitamente o esquema desta aplicação, use `uv run academia banco criar --recriar`. A carga inicial pode ser repetida sem duplicar os registros de exemplo e é opcional.

## API

```sh
uv run uvicorn academia.api:app --reload
```

Abra [http://localhost:8000/docs](http://localhost:8000/docs) para explorar os endpoints. As coleções `/planos`, `/alunos`, `/instrutores`, `/avaliacoes`, `/treinos`, `/exercicios` e `/itens-treino` oferecem criação (`POST`), listagem (`GET`), obtenção (`GET /{id}`), atualização parcial (`PATCH`) e remoção (`DELETE`). Listagens aceitam `limit` (1–100), `offset` e filtros por entidade. O identificador de item de treino é composto por `id_treino` e `id_exercicio`.

Exemplo de criação:

```sh
curl -X POST http://localhost:8000/planos \
  -H 'Content-Type: application/json' \
  -d '{"nome_plano":"Plano demonstração","valor_mensal":"49.90","duracao_meses":1}'
```

Uma resposta de sucesso inclui o `id_plano` gerado. A API usa `404` para item inexistente, `409` para conflito de unicidade e `422` para validação ou regra de negócio. Os relatórios do TP2 estão em `/relatorios/*`, incluindo `/relatorios/instrutores-treinos?max_treinos=3`, com `LEFT JOIN`, agrupamento e `HAVING`.

Exemplo de resposta para a criação acima (o identificador é gerado pelo banco):

```json
{
  "id_plano": 11,
  "nome_plano": "Plano demonstração",
  "valor_mensal": "49.90",
  "duracao_meses": 1
}
```

As operações de negócio também estão na API: `POST /negocio/treinos-completos`
recebe `{"treino": {...}, "itens": [...]}` e grava tudo em uma transação;
`PATCH /alunos/{id_aluno}/plano?id_plano=...` altera o plano; e
`POST /negocio/exercicios-lote` recebe uma lista JSON de exercícios.

## CLI

Todos os comandos podem ser vistos com `uv run academia --help`. Exemplos:

```sh
uv run academia crud planos criar --dados '{"nome_plano":"Plano CLI","valor_mensal":"29.90","duracao_meses":1}'
uv run academia crud planos listar --filtros '{"nome_plano":"Plano CLI"}'
uv run academia crud planos obter 11
uv run academia crud planos atualizar 11 --dados '{"valor_mensal":"32.90"}'
uv run academia crud planos remover 11
uv run academia crud avaliacoes listar --filtros '{"id_aluno":1}'
uv run academia crud itens-treino obter 1 1
uv run academia crud itens-treino atualizar 1 1 --dados '{"carga_kg":"22.50"}'
uv run academia negocio alterar-plano-aluno 1 2
uv run academia relatorio instrutores-treinos --max-treinos 3
```

As duas interfaces cobrem o CRUD das sete entidades; o item de treino usa a chave composta `id_treino id_exercicio`. CLI e API delegam a validação aos DTOs Pydantic e chamam os mesmos serviços. Erros de domínio são escritos em português no `stderr`; códigos de saída distintos: `3` dados inválidos, `4` inexistente, `5` conflito, `6` regra de negócio, `7` integridade do banco, `8` outro erro de domínio e `9` erro PostgreSQL. Argumentos inválidos são reportados pelo `argparse` com código `2`.

Exemplo de saída da CLI para `listar`:

```json
[
  {
    "id_plano": 11,
    "nome_plano": "Plano CLI",
    "valor_mensal": "29.90",
    "duracao_meses": 1
  }
]
```

Uma operação que cria treino com itens grava tudo na mesma transação. Também é possível cadastrar exercícios em lote pela CLI:

```sh
uv run academia negocio criar-treino --dados '{"treino":{"id_aluno":1,"id_instrutor":1,"objetivo":"Força"},"itens":[{"id_exercicio":1,"series":3,"repeticoes":10,"carga_kg":"20.00","ordem":1}]}'
uv run academia negocio cadastrar-exercicios-lote --dados '[{"nome_exercicio":"Agachamento teste","grupo_muscular":"Pernas"}]'
```

## Docker Compose

Configure `.env` (inclua uma senha `PGPASSWORD`) e execute:

```sh
docker compose up -d --build
docker compose exec app academia banco criar
docker compose exec app academia banco povoar
docker compose exec app academia crud planos listar
```

O serviço `app` aguarda o healthcheck do PostgreSQL e conecta usando o hostname `db` na porta interna `5432`. Por padrão, o Compose também publica o banco no host em `5432` (`DB_PUBLISHED_PORT`); se essa porta já estiver ocupada no seu computador, configure outra, como `5433`, no `.env`. A API fica publicada em `http://localhost:8000/docs`. Para executar somente um comando CLI sem manter a API ativa, use, por exemplo, `docker compose run --rm app academia relatorio resumo-planos`.

## Testes

Os testes precisam de um PostgreSQL real e recriam o esquema da base informada. Crie uma base descartável exclusiva para os testes e defina `TEST_DATABASE_URL`, sem apontá-la para uma base com dados importantes:

```sh
TEST_DATABASE_URL='postgresql://academia:senha@localhost:5432/academia_test' uv run pytest
```

Sem essa variável, pytest marca os testes de integração como ignorados. A suíte cobre CRUD, validação, tradução de unicidade, HTTP `404`/`409`/`422`, relatório com junção externa e rollback após inserir o treino e um item, confirmando que nenhuma das duas tabelas reteve dados.

## Estrutura e decisões

- `src/academia/api.py` e `src/academia/cli.py`: interfaces sem SQL de negócio.
- `services.py`: regras de domínio, transações e conversão de erros.
- `repositories.py`: operações parametrizadas no PostgreSQL.
- `sql/`: DDL, carga inicial, visões e consultas dos relatórios do TP2.
- `dto.py`: validação Pydantic e modelos de entrada e saída.

O esquema do TP2 preserva suas chaves substitutas (`id_*`) e as restrições naturais de unicidade. Os relatórios `resumo-planos`, `painel-alunos`, `alunos-avaliacoes`, `divisao-grupos-musculares`, `volume-grupo-muscular` e `instrutores-treinos` estão disponíveis pelas duas interfaces.
