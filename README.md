# BIOCAD Gantt AI

MVP AI-native планировщик Ганта: интерактивная диаграмма Ганта, импорт/экспорт Excel и редактирование плана на естественном языке через AI-чат.

## Стек

- **Frontend:** React, TypeScript, Vite, [@svar-ui/react-gantt](https://www.npmjs.com/package/@svar-ui/react-gantt)
- **Backend:** FastAPI, SQLAlchemy 2.x (async), Alembic, uv
- **Database:** PostgreSQL 16
- **LLM:** OpenRouter API
- **Agent tools:** MCP (Model Context Protocol)

## Структура проекта

```text
biocad-gantt-ai/
├── README.md
├── docker-compose.yaml
├── .gitignore
├── app/
│   ├── backend/          # Приложение FastAPI
│   └── frontend/         # Приложение React + Vite
├── local/
│   └── db/               # Локальный сервис PostgreSQL
│       ├── .env.example
│       ├── .gitignore
│       └── data/         # Данные PostgreSQL (не в git)
├── docs/
├── examples/
└── scripts/
    ├── dev/              # Скрипты локальной разработки
    │   ├── db/           # PostgreSQL
    │   ├── backend/      # Backend (FastAPI)
    │   └── frontend/     # Frontend (Vite)
    └── prod/             # Продакшен-скрипты (заглушки)
```

## Архитектура окружения

У каждого слоя свой файл `.env`. Они **не** смешиваются:

| Слой | Файл окружения | Назначение |
|------|----------------|------------|
| PostgreSQL | `local/db/.env` | Учётные данные Docker-контейнера |
| Backend | `app/backend/.env` | Приложение FastAPI, URL БД, OpenRouter |
| Frontend | `app/frontend/.env` | Переменные сборки Vite |

Скопируйте `.env.example` в `.env` в каждой директории для локальной разработки. В git коммитятся только файлы `.env.example`.

## Локальная разработка

### 1. Запуск PostgreSQL

```bash
./scripts/dev/db/up.sh
```

PostgreSQL работает в Docker. Данные хранятся в `local/db/data/`.

### 2. Остановка dev-инфраструктуры

```bash
./scripts/dev/db/down.sh
```

Данные в `local/db/data/` сохраняются.

### 3. Запуск backend

```bash
./scripts/dev/backend/up.sh
```

Health check: http://localhost:8000/health

Остановка:

```bash
./scripts/dev/backend/down.sh
```

Альтернатива (foreground, для отладки):

```bash
cd app/backend
uv sync
uv run uvicorn app.main:app --reload
```

### 4. Запуск frontend

```bash
./scripts/dev/frontend/up.sh
```

Откройте http://localhost:5173

Остановка:

```bash
./scripts/dev/frontend/down.sh
```

Альтернатива (foreground, для отладки):

```bash
cd app/frontend
npm install
npm run dev
```

## Реализованный этап: модель плана и API

На текущем этапе реализованы:

- единая модель задачи (`Task`) на backend и frontend;
- seed-данные и расчёт дат расписания;
- импорт и экспорт Excel;
- plan API endpoints;
- минимальный frontend: загрузка seed, Gantt, Excel I/O, chat-заглушка.

### Модель задачи

| Поле | Тип | Описание |
|------|-----|----------|
| `id` | string | Уникальный идентификатор |
| `name` | string | Название задачи |
| `description` | string? | Описание |
| `assignee` | string? | Исполнитель |
| `duration` | int (>0) | Длительность в календарных днях |
| `predecessors` | string[] | ID предшественников |
| `start_date` | date? | Дата начала (после пересчёта) |
| `end_date` | date? | Дата окончания, полуинтервал (исключительно) |
| `start_offset_days` | int | Смещение старта относительно базовой даты (default `0`) |

### Excel-формат

Импорт (`examples/sample_plan.xlsx`):

| задача | описание | исполнитель | длительность | предшественники |
|--------|----------|-------------|--------------|-----------------|

Предшественники указываются по **названию задачи**, через запятую.

Экспорт добавляет колонки `дата начала` и `дата окончания` в формате `YYYY-MM-DD`.

### Backend endpoints

| Method | Path | Описание |
|--------|------|----------|
| `GET` | `/health` | Health check |
| `GET` | `/api/plan/seed` | Seed-план с пересчитанными датами |
| `POST` | `/api/plan/recalculate` | Пересчёт дат |
| `POST` | `/api/plan/import-excel` | Импорт `.xlsx` |
| `POST` | `/api/plan/export-excel` | Экспорт `.xlsx` |
| `POST` | `/api/plan/chat` | AI-чат: редактирование плана через OpenRouter |

Swagger: http://localhost:8000/docs

### Проверка API

```bash
cd app/backend
uv sync
uv run uvicorn app.main:app --reload
```

```bash
curl http://localhost:8000/health
curl http://localhost:8000/api/plan/seed
curl -X POST http://localhost:8000/api/plan/import-excel \
  -F "file=@examples/sample_plan.xlsx"
```

Пример Excel: [`examples/sample_plan.xlsx`](examples/sample_plan.xlsx)

## AI chat

Пользователь описывает изменения плана на естественном языке в правой панели чата. Frontend отправляет `POST /api/plan/chat` с текущими задачами; backend вызывает OpenRouter, получает структурированный JSON-action, применяет его через MCP-compatible internal tools и возвращает обновлённый план с пересчитанными датами.

### Настройка OpenRouter

Ключ и параметры читаются только из [`app/backend/.env`](app/backend/.env) (не коммитить):

```env
OPENROUTER_API_KEY=
OPENROUTER_BASE_URL=https://openrouter.ai/api/v1
OPENROUTER_MODEL=openrouter/auto
OPENROUTER_APP_NAME=biocad-gantt-ai
OPENROUTER_SITE_URL=http://localhost:5173
```

Скопируйте шаблон: `cp app/backend/.env.example app/backend/.env` и укажите свой ключ. Если `OPENROUTER_MODEL` пустой, используется `openrouter/auto`.

### Поддерживаемые команды (через LLM)

LLM выбирает одно действие: `add_task`, `update_task`, `move_task`, `change_assignee`, `change_duration`, `add_dependency`, `remove_dependency`, `delete_task`, `noop`.

Примеры фраз:

- «Добавь задачу "Тестирование" длительностью 3 дня после "Разработка frontend"»
- «Поменяй исполнителя задачи "Импорт Excel" на Ивана»
- «Перенеси задачу "Разработка backend" на 2 дня позже»
- «Удали задачу "Старый этап"»

Backend применяет action через [`app/backend/app/mcp_server/tools.py`](app/backend/app/mcp_server/tools.py). Полноценный отдельный MCP server process — в [roadmap](docs/ROADMAP_TO_PRODUCTION.md).

### Проверка chat API

```bash
# Получить seed-план
curl -s http://localhost:8000/api/plan/seed -o /tmp/seed.json

# Отправить команду (подставьте tasks из seed.json)
curl -X POST http://localhost:8000/api/plan/chat \
  -H "Content-Type: application/json" \
  -d '{"message":"Поменяй исполнителя задачи \"Разработка backend API\" на Иван","tasks":[...]}'
```

Без `OPENROUTER_API_KEY` endpoint вернёт `503`.

## Примечания

- **Диаграмма Ганта** использует `@svar-ui/react-gantt` с базовой отрисовкой seed/import-плана.
- **PostgreSQL** для dev запускается через Docker Compose; plan endpoints пока не используют БД.
- **Продакшен**-скрипты в `scripts/prod/` — заглушки; полный Docker-деплой будет позже.

## Дорожная карта (следующие этапы)

- [x] Тестовые/seed-данные для диаграммы Ганта
- [x] Базовая отрисовка диаграммы Ганта с `@svar-ui/react-gantt`
- [x] Импорт Excel
- [x] Экспорт Excel
- [x] UI AI-чата и интеграция с backend
- [x] MCP-compatible tools для работы с планом
- [x] Интеграция с OpenRouter LLM
- [ ] Персистентность PostgreSQL (модели + миграции)
- [ ] Продакшен-деплой (Docker: postgres + backend + frontend)

Подробнее: [`docs/ROADMAP_TO_PRODUCTION.md`](docs/ROADMAP_TO_PRODUCTION.md)
