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

## Тесты

```bash
uv sync --group dev
uv run pytest
```

Опционально покрытие:

```bash
uv add --group dev pytest-cov
uv run pytest --cov=app --cov-report=term-missing
```

## Plan API

| Method | Path | Описание |
|--------|------|----------|
| `GET` | `/api/plan/seed` | Seed-план из `app/seed/tasks.json` с пересчитанными датами |
| `POST` | `/api/plan/recalculate` | Пересчёт дат по задачам и `project_start_date` |
| `POST` | `/api/plan/import-excel` | Импорт `.xlsx` (multipart `file`) |
| `POST` | `/api/plan/export-excel` | Экспорт плана в `.xlsx` |
| `POST` | `/api/plan/chat` | Chat-заглушка (план не меняется) |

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

### Модель задачи

Схемы: `app/schemas/plan.py` — `Task`, `Plan`, `RecalculatePlanRequest/Response`, `ChatRequest/Response`.

### Сервисы

- `app/services/schedule.py` — расчёт дат (топологическая сортировка, валидация зависимостей)
- `app/services/excel.py` — импорт/экспорт Excel (`pandas` + `openpyxl`)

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

```
app/backend/
├── pyproject.toml, uv.lock, .python-version
├── .env.example, .env (локально)
├── alembic.ini, alembic/
└── app/  (код FastAPI)
```

### Корень `app/backend/`

| Файл | Назначение | Git |
|------|------------|-----|
| `pyproject.toml` | Манифест проекта и зависимости (FastAPI, SQLAlchemy, Alembic и др.) | отслеживается |
| `uv.lock` | Lock-файл uv: точные версии зависимостей | отслеживается |
| `.python-version` | Версия Python для uv/pyenv (3.12) | отслеживается |
| `README.md` | Документация backend | отслеживается |
| `.env.example` | Шаблон переменных окружения без секретов | отслеживается (`!.env.example` в корневом `.gitignore`) |
| `.env` | Локальные секреты и настройки (копируется из `.env.example`) | игнорируется |
| `.gitignore` | Правила игнорирования для backend | отслеживается |
| `alembic.ini` | Конфиг Alembic: путь к скриптам, логирование | отслеживается |

### `app/` — код приложения

| Файл | Назначение | Git |
|------|------------|-----|
| `app/main.py` | Точка входа FastAPI: CORS, подключение роутеров | отслеживается |
| `app/core/config.py` | Настройки из `.env` через Pydantic Settings | отслеживается |
| `app/api/routes/health.py` | Роут `GET /health` | отслеживается |
| `app/api/routes/plan.py` | Plan API: seed, recalculate, import/export Excel, chat | отслеживается |
| `app/schemas/plan.py` | Pydantic-модели плана и задач | отслеживается |
| `app/seed/tasks.json` | Seed-данные для `/api/plan/seed` | отслеживается |
| `app/services/schedule.py` | Расчёт дат расписания | отслеживается |
| `app/services/excel.py` | Импорт/экспорт Excel | отслеживается |
| `app/db/models.py` | Базовый класс SQLAlchemy `Base` | отслеживается |
| `app/db/session.py` | Async engine, фабрика сессий, dependency `get_db()` | отслеживается |
| `app/llm/openrouter.py` | HTTP-клиент OpenRouter (заготовка) | отслеживается |
| `app/mcp_server/server.py` | MCP-сервер для инструментов плана (заготовка) | отслеживается |
| `app/services/` | Пакет для будущей бизнес-логики | отслеживается |
| `__init__.py` в пакетах | Маркеры Python-пакетов (`app`, `api`, `core`, `db`, `llm`, `mcp_server`, `services`, `routes`) | отслеживаются |

### `alembic/` — миграции БД

| Файл | Назначение | Git |
|------|------------|-----|
| `alembic/env.py` | Async-окружение миграций; URL БД из `settings` | отслеживается |
| `alembic/script.py.mako` | Mako-шаблон для генерации новых миграций | отслеживается |
| `alembic/versions/.gitkeep` | Placeholder, чтобы Git хранил пустую папку `versions/` | отслеживается |
| `alembic/versions/*.py` | Файлы миграций (пока нет) | отслеживаются при создании |

### Игнорируемые файлы

Следующие пути **не попадают в репозиторий** — правила заданы в [`.gitignore`](.gitignore) backend и дополняются корневым [`.gitignore`](../../.gitignore):

| Паттерн | Почему игнорируется |
|---------|---------------------|
| `.env` | Секреты и локальная конфигурация |
| `.venv/` | Виртуальное окружение, создаётся командой `uv sync` |
| `__pycache__/`, `*.pyc` | Кэш байткода Python |
| `.pytest_cache/`, `.ruff_cache/`, `.mypy_cache/` | Кэш тестов, линтера и type checker |
| `.coverage`, `htmlcov/` | Отчёты покрытия тестами |
| `dist/`, `build/`, `*.egg-info/` | Артефакты сборки пакета |
| `.run/` | Конфиги запуска IDE (JetBrains) |

Корневой `.gitignore` дополнительно игнорирует `.env.*` (кроме `.env.example`), а также общие `__pycache__/`, `.venv/` и другие артефакты на уровне всего репозитория.
