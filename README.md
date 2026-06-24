# BIOCAD Gantt AI

MVP AI-native планировщик Ганта: интерактивная диаграмма Ганта, импорт/экспорт Excel и редактирование плана на естественном языке через AI-чат.

## Содержание репозитория

- [Демо](#демо)
- [Запуск](#локальная-разработка) · [Docker](#полный-запуск-через-docker-канонический-деплой-mvp)
- [Архитектура](#архитектура-приложения)
- [Принятые решения](#принятые-архитектурные-решения)
- [ИИ-ассистенты при разработке](#использование-ии-ассистентов-при-разработке)
- [Пример Excel](examples/sample_plan.xlsx)
- [Roadmap to production](docs/ROADMAP_TO_PRODUCTION.md)

## Демо

Сценарий: **импорт Excel → правка плана через AI-чат → экспорт Excel**.

Для воспроизведения используйте [`examples/sample_plan.xlsx`](examples/sample_plan.xlsx).

[Скачать demo.mp4](docs/demo.mp4)

<video src="docs/demo.mp4" controls width="800"></video>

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
│   ├── demo.mp4                      # Демо-видео основного сценария
│   └── ROADMAP_TO_PRODUCTION.md
├── examples/
│   └── sample_plan.xlsx              # Пример Excel для импорта
└── scripts/
    ├── dev/              # Скрипты локальной разработки
    │   ├── db/           # PostgreSQL
    │   ├── backend/      # Backend (FastAPI)
    │   └── frontend/     # Frontend (Vite)
    └── prod/             # Legacy-обёртки; канонический деплой — docker compose
```

## Архитектура приложения

```mermaid
flowchart LR
  Browser["React frontend"] -->|"REST /api/plan/*"| FastAPI
  FastAPI --> Schedule["schedule.py"]
  FastAPI --> Excel["excel.py"]
  FastAPI --> Agent["agent.py"]
  Agent --> OpenRouter["OpenRouter API"]
  Agent --> Tools["mcp_server/tools.py\nin-process"]
  Tools --> Schedule
  FastAPI -.->|"настроен, не используется"| PostgreSQL
```

- **Frontend** — React-приложение; план и история чата хранятся в state компонентов.
- **Backend** — stateless Plan API: план передаётся в теле каждого запроса.
- **Agent** — OpenRouter возвращает JSON-action; backend применяет его через in-process MCP-compatible tools и пересчитывает даты.
- **PostgreSQL** — поднят в Docker Compose, Alembic настроен; plan endpoints пока не пишут в БД.

Подробнее: [`app/backend/README.md`](app/backend/README.md), [`app/frontend/README.md`](app/frontend/README.md).

## Принятые архитектурные решения

| Решение | Почему |
|---------|--------|
| Stateless plan API — план в каждом запросе | MVP: один пользователь, один план в сессии браузера |
| MCP-compatible tools in-process, не отдельный MCP server | Быстрее MVP; [`server.py`](app/backend/app/mcp_server/server.py) — заготовка |
| OpenRouter как LLM-провайдер | Единый API, выбор модели через env |
| PostgreSQL в compose, но без ORM-моделей плана | Подготовка к персистентности; Alembic настроен |
| Деплой через `docker compose` из корня | Единый способ для internal/demo MVP |
| Unit-тесты offline (pytest-socket, mock LLM) | CI без трат токенов OpenRouter |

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

## Тесты

```bash
# Backend (из app/backend)
uv sync --group dev && uv run pytest

# Frontend (из app/frontend)
npm install && npm run test:run
```

- Backend CI: [`.github/workflows/backend-tests.yml`](.github/workflows/backend-tests.yml) (порог покрытия 85%).
- Frontend CI пока только локально (`npm run test:run`).
- LLM integration-тесты — вручную, с реальным API key: [`app/backend/tests/integration/llm/README.md`](app/backend/tests/integration/llm/README.md).

Подробнее: [`app/backend/README.md`](app/backend/README.md#тесты), [`app/frontend/README.md`](app/frontend/README.md#тесты).

## Использование ИИ-ассистентов при разработке

При создании проекта использовались ИИ-ассистенты как **инструменты разработки**. Это не путать с **ИИ в продукте** — runtime-чатом приложения через OpenRouter (`POST /api/plan/chat`).

| Область | Cursor | ChatGPT |
|---------|--------|---------|
| Архитектура MVP | Планирование структуры backend/frontend, docker-compose | Обсуждение подходов: stateless API, MCP in-process |
| Backend | FastAPI routes, schedule engine, excel import/export, agent + tools, pytest | Промпты для сложных задач |
| Frontend | React-компоненты, planApi, Gantt, ChatPanel, Vitest | UX-идеи |
| DevOps | Dockerfile, nginx proxy, настройка домена biocad.alex28.ru | — |
| Документация | README, ROADMAP | Структура разделов |

Типичный рабочий процесс: ChatGPT — обсуждение подхода и формулировка задачи; Cursor — реализация, рефакторинг, тесты и отладка по коду репозитория.

## Реализованный этап: модель плана и API

На текущем этапе реализованы:

- единая модель задачи (`Task`) на backend и frontend;
- seed-данные и расчёт дат расписания;
- импорт и экспорт Excel;
- plan API endpoints;
- минимальный frontend: загрузка seed, Gantt, Excel I/O, AI-чат подключён к backend.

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

Без `OPENROUTER_API_KEY` endpoint вернёт `500`.

## Validation and errors

Backend возвращает ошибки в формате FastAPI `{"detail": "..."}`. Frontend показывает текст `detail` пользователю.

### Excel

- отсутствующие обязательные колонки;
- пустое название задачи;
- некорректная длительность (пустая, не число, дробная, ≤ 0);
- неизвестный предшественник;
- повторяющиеся названия задач;
- повреждённый или нечитаемый `.xlsx`.

### План и зависимости

- пустой `id` или `name`;
- `duration <= 0`;
- дублирующиеся `id`;
- ссылка на несуществующего предшественника;
- циклические зависимости.

### AI-чат

- невалидный JSON от LLM;
- некорректная команда от ИИ;
- неизвестное действие;
- задача или предшественник не найдены;
- попытка удалить задачу, от которой зависят другие;
- отсутствие OpenRouter API key (`500`);
- ошибка LLM-провайдера (`502`).

Неожиданные ошибки сервера возвращают `500` с сообщением «Внутренняя ошибка сервера.» без traceback.

## Docker

### Локальная разработка

PostgreSQL:

```bash
./scripts/dev/db/up.sh
```

Backend локально:

```bash
cd app/backend
uv sync
uv run uvicorn app.main:app --reload
```

Frontend локально:

```bash
cd app/frontend
npm install
npm run dev
```

### Полный запуск через Docker (канонический деплой MVP)

Чеклист перед деплоем:

1. `cp local/db/.env.example local/db/.env`
2. `cp app/backend/.env.example app/backend/.env` и указать `OPENROUTER_API_KEY`
3. `docker compose -f docker-compose.yaml up --build -d`
4. Проверить (локально): http://localhost:8080, http://localhost:8000/health, http://localhost:8000/docs
5. Smoke: seed → chat → export Excel

После смены `VITE_API_BASE_URL` нужен **rebuild** frontend-образа (`up --build`).

```bash
docker compose -f docker-compose.yaml up --build
```

После запуска (локально):

- frontend: http://localhost:8080
- backend: http://localhost:8000
- Swagger: http://localhost:8000/docs
- PostgreSQL: localhost:5432

### Деплой на домен (biocad.alex28.ru)

Frontend в Docker проксирует `/api/*` и `/health` на backend-контейнер; сборка использует пустой `VITE_API_BASE_URL` — браузер обращается к API по относительным путям (`/api/plan/...`).

Схема с внешним nginx на сервере:

- `:80` / `:443` → `localhost:8080` (frontend-контейнер)
- `/docs` → `localhost:8000/docs` (Swagger напрямую на backend)

Проверка на домене:

- http://biocad.alex28.ru/ — SPA
- http://biocad.alex28.ru/health — `{"status":"ok"}`
- http://biocad.alex28.ru/docs — Swagger
- DevTools → Network: запросы на `/api/plan/*`, не на `localhost:8000`

Если Swagger не загружает схему, добавьте на host nginx проксирование `/openapi.json` → `localhost:8000/openapi.json`.

Остановка:

```bash
docker compose -f docker-compose.yaml down
```

Данные PostgreSQL сохраняются в `local/db/data/`.

## Примечания

- **Диаграмма Ганта** использует `@svar-ui/react-gantt` с базовой отрисовкой seed/import-плана.
- **PostgreSQL** для dev запускается через Docker Compose; plan endpoints пока не используют БД.
- **Деплой MVP** — `docker compose -f docker-compose.yaml up --build` из корня; `scripts/prod/` — legacy-обёртки над compose.

## Дорожная карта (следующие этапы)

- [x] Тестовые/seed-данные для диаграммы Ганта
- [x] Базовая отрисовка диаграммы Ганта с `@svar-ui/react-gantt`
- [x] Импорт Excel
- [x] Экспорт Excel
- [x] UI AI-чата и интеграция с backend
- [x] MCP-compatible tools для работы с планом
- [x] Интеграция с OpenRouter LLM
- [ ] Персистентность PostgreSQL (модели + миграции)
- [x] Продакшен-деплой (Docker: postgres + backend + frontend)

Полный документ: [Roadmap to production](docs/ROADMAP_TO_PRODUCTION.md) — технические долги, риски, порядок закрытия до боевого состояния.
