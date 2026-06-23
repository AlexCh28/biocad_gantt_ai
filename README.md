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

## Примечания

- **Интеграция с LLM** будет использовать [OpenRouter](https://openrouter.ai/) (`OPENROUTER_API_KEY` в `app/backend/.env`).
- **Диаграмма Ганта** использует `@svar-ui/react-gantt` (на текущем этапе — заглушка).
- **PostgreSQL** для dev запускается через Docker Compose; backend и frontend пока работают локально вне Docker.
- **Продакшен**-скрипты в `scripts/prod/` — заглушки; полный Docker-деплой будет позже.

## Дорожная карта (следующие этапы)

- [ ] Тестовые/seed-данные для диаграммы Ганта
- [ ] Отрисовка диаграммы Ганта с `@svar-ui/react-gantt`
- [ ] Импорт Excel
- [ ] Экспорт Excel
- [ ] UI AI-чата и интеграция с backend
- [ ] MCP-инструменты для работы с планом
- [ ] Интеграция с OpenRouter LLM
- [ ] Персистентность PostgreSQL (модели + миграции)
- [ ] Продакшен-деплой (Docker: postgres + backend + frontend)
