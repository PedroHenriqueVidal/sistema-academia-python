FROM python:3.12-slim

COPY --from=ghcr.io/astral-sh/uv:0.13.13 /uv /uvx /bin/

ENV UV_NO_DEV=1 \
    UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    PATH="/app/.venv/bin:$PATH"

WORKDIR /app

COPY pyproject.toml uv.lock README.md ./
COPY src ./src
COPY sql ./sql

RUN uv sync --locked --no-dev

CMD ["sh", "-c", "uv run uvicorn \"$APP_MODULE\" --host 0.0.0.0 --port 8000"]
