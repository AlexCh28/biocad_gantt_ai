# BIOCAD Gantt AI — Backend

FastAPI. Обзор проекта: [корневой README](../../README.md).

## Требования

Python 3.12+, [uv](https://docs.astral.sh/uv/)

## Быстрый старт

```bash
cp .env.example .env
uv sync
uv run uvicorn app.main:app --reload
```

Health: http://localhost:8000/health · Swagger: http://localhost:8000/docs

Альтернатива из корня: `./scripts/dev/backend/up.sh`

## Окружение

Переменные — в [`.env.example`](.env.example). Для AI-чата нужен `OPENROUTER_API_KEY`.

## Тесты

```bash
uv sync --group dev
uv run pytest
```

Unit-тесты offline (`pytest-socket`, mock LLM). Покрытие: `uv run pytest --cov=app --cov-report=term-missing`.

LLM integration (вручную): `uv run pytest --run-llm -m llm_integration` — см. [tests/integration/llm/README.md](tests/integration/llm/README.md).

## БД

Alembic и `DATABASE_URL` настроены; plan routes пока stateless. PostgreSQL для dev: `../../scripts/dev/db/up.sh`.
