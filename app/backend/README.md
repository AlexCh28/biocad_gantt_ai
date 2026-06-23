# BIOCAD Gantt AI — Backend

FastAPI backend for the AI-native Gantt planner.

## Prerequisites

- Python 3.12+
- [uv](https://docs.astral.sh/uv/)

## Setup

```bash
cp .env.example .env
uv sync
```

## Run locally

```bash
uv run uvicorn app.main:app --reload
```

Health check: `GET http://localhost:8000/health`

## Database migrations

Alembic is configured for async SQLAlchemy. Run commands from `app/backend`:

```bash
# Create a new migration (after adding models)
uv run alembic revision --autogenerate -m "describe change"

# Apply migrations
uv run alembic upgrade head

# Roll back one migration
uv run alembic downgrade -1
```

Ensure PostgreSQL is running (`../../scripts/dev/up.sh`) before applying migrations.

## Environment

Backend reads configuration from `app/backend/.env`. See `.env.example` for available variables.
