# BIOCAD Gantt AI — Backend

Backend на FastAPI для AI-native планировщика Ганта.

## Требования

- Python 3.12+
- [uv](https://docs.astral.sh/uv/)

## Настройка

```bash
cp .env.example .env
uv sync
```

## Локальный запуск

```bash
uv run uvicorn app.main:app --reload
```

Health check: `GET http://localhost:8000/health`

## Миграции базы данных

Alembic настроен для async SQLAlchemy. Команды выполняйте из `app/backend`:

```bash
# Создать новую миграцию (после добавления моделей)
uv run alembic revision --autogenerate -m "описание изменения"

# Применить миграции
uv run alembic upgrade head

# Откатить одну миграцию
uv run alembic downgrade -1
```

Перед применением миграций убедитесь, что PostgreSQL запущен (`../../scripts/dev/db/up.sh`).

## Окружение

Backend читает конфигурацию из `app/backend/.env`. Доступные переменные — в `.env.example`.
