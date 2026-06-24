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

Альтернатива из корня репозитория: `./scripts/dev/backend/up.sh`

## Архитектура backend

Цепочка обработки запросов:

```text
api/routes/plan.py
  ├── schedule.py      — пересчёт дат, валидация зависимостей
  ├── excel.py         — импорт/экспорт .xlsx
  └── agent.py         — AI-чат
        ├── llm/openrouter.py  — HTTP-клиент OpenRouter
        └── mcp_server/tools.py — применение JSON-action к плану
              └── schedule.py  — пересчёт после изменений
```

Общая архитектура приложения: [корневой README](../../README.md#архитектура-приложения).

## Принятые решения

- **Async SQLAlchemy + Alembic** — инфраструктура БД готова; plan routes пока stateless.
- **Pydantic v2** — схемы плана (`schemas/plan.py`) и AI-действий (`schemas/agent.py`).
- **In-process MCP tools** — [`mcp_server/tools.py`](app/mcp_server/tools.py) вызываются напрямую; [`server.py`](app/mcp_server/server.py) — заготовка отдельного MCP server.
- **Offline unit-тесты** — `pytest-socket` блокирует сеть; OpenRouter мокируется в тестах.

## Тесты

Unit-тесты работают **offline**: реальный OpenRouter/LLM не вызывается, токены не тратятся.

Защита на уровне инфраструктуры:

- `pytest-socket` блокирует исходящие сетевые вызовы в обычном `pytest`
- в `tests/conftest.py` задаётся фейковый `OPENROUTER_API_KEY` до импорта приложения
- тесты с `@pytest.mark.llm_integration` пропускаются по умолчанию

```bash
uv sync --group dev
uv run pytest
```

Покрытие:

```bash
uv run pytest --cov=app --cov-report=term-missing
```

LLM integration-тесты (только вручную, с реальным API key в `.env`):

```bash
uv run pytest --run-llm -m llm_integration
```

См. [`tests/integration/llm/README.md`](tests/integration/llm/README.md).

## Plan API

| Method | Path | Описание |
|--------|------|----------|
| `GET` | `/api/plan/seed` | Seed-план из `app/seed/tasks.json` с пересчитанными датами |
| `POST` | `/api/plan/recalculate` | Пересчёт дат по задачам и `project_start_date` |
| `POST` | `/api/plan/import-excel` | Импорт `.xlsx` (multipart `file`) |
| `POST` | `/api/plan/export-excel` | Экспорт плана в `.xlsx` |
| `POST` | `/api/plan/chat` | AI-чат: OpenRouter + MCP-compatible tools |

Swagger: http://localhost:8000/docs

### Примеры

```bash
curl http://localhost:8000/api/plan/seed
```

```bash
curl -X POST http://localhost:8000/api/plan/import-excel \
  -F "file=@../../examples/sample_plan.xlsx"
```

```bash
curl -X POST http://localhost:8000/api/plan/export-excel \
  -H "Content-Type: application/json" \
  -d '{"tasks":[]}' \
  --output gantt-plan.xlsx
```

```bash
curl -s http://localhost:8000/api/plan/seed > /tmp/seed.json

curl -X POST http://localhost:8000/api/plan/chat \
  -H "Content-Type: application/json" \
  -d '{"message":"Поменяй исполнителя задачи task-3 на Иван","tasks":[{"id":"task-1","name":"A","duration":1,"predecessors":[]}]}'
```

Требуется `OPENROUTER_API_KEY` в `.env`. Без ключа — `500`.

### Модель задачи

Схемы: `app/schemas/plan.py` — `Task`, `Plan`, `RecalculatePlanRequest/Response`, `ChatRequest/Response`.

### Сервисы

- `app/services/schedule.py` — расчёт дат (топологическая сортировка, валидация зависимостей, `start_offset_days`)
- `app/services/excel.py` — импорт/экспорт Excel (`pandas` + `openpyxl`)
- `app/services/agent.py` — AI-чат: prompt, OpenRouter, применение action
- `app/mcp_server/tools.py` — MCP-compatible tools для изменения плана
- `app/schemas/agent.py` — Pydantic-схемы AI-действий
- `app/llm/openrouter.py` — HTTP-клиент OpenRouter

### Seed-данные

`app/seed/tasks.json` — тестовый план из 6 задач.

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

## Структура проекта

```text
app/backend/
├── pyproject.toml, uv.lock, .python-version
├── .env.example, .env (локально)
├── alembic.ini, alembic/
├── app/
│   ├── main.py              # FastAPI entry point
│   ├── core/config.py       # Pydantic Settings
│   ├── api/routes/          # health, plan
│   ├── schemas/             # plan, agent
│   ├── services/            # schedule, excel, agent
│   ├── llm/openrouter.py
│   ├── mcp_server/          # tools.py, server.py (stub)
│   ├── db/                  # models, session (scaffold)
│   └── seed/tasks.json
└── tests/
```

## ИИ при разработке

При создании backend использовались Cursor (код, отладка) и ChatGPT (консультации, промпты). Подробнее: [корневой README](../../README.md#использование-ии-ассистентов-при-разработке).
