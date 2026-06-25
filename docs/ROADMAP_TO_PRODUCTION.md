# Roadmap to Production

Дорожная карта после MVP AI-чата. Целевой сценарий деплоя: **Docker Compose на одном сервере**.

Документ фиксирует: что уже сделано, осознанные ограничения, технический долг по слоям, риски и порядок закрытия.

## Статус MVP (выполнено)

- [x] Plan API: seed, recalculate, import/export Excel
- [x] Schedule engine (зависимости, валидация, пересчёт дат)
- [x] AI chat: OpenRouter + in-process MCP-compatible tools
- [x] Frontend: Gantt, Excel I/O, ChatPanel
- [x] Docker Compose: postgres + backend + frontend
- [x] Backend unit-тесты (порог покрытия 85%), frontend Vitest
- [x] OpenAPI / Swagger (`/docs`)

## Осознанно принятые ограничения MVP

Эти пункты **не блокируют деплой** MVP:

| Ограничение | Обоснование |
|-------------|-------------|
| Нет персистентности плана в PostgreSQL | План живёт в браузере; API stateless |
| Нет auth / multi-tenant | Internal demo на доверенной сети |
| MCP tools in-process, без отдельного MCP server process | Достаточно для MVP; `server.py` — future work |
| Нет confirmation step для `delete_task` | Пользователь видит результат сразу; undo — позже |
| Нет rate limiting на `/api/plan/chat` | Один пользователь / доверенная сеть |
| Нет мониторинга и алертов | Ручной контроль при demo |
| Нет OpenRouter fallback/retry/очереди | Ошибка 502 пользователю достаточна для MVP |
| Нет лимитов на размер плана | Seed ~6 задач; риск принят |
| Нет аудит-лога действий агента | Логи uvicorn достаточны для demo |
| Chat history только в React state | Потеря при refresh — OK для demo |
| Health check без проверки DB/OpenRouter | Простой liveness для compose |
| Frontend без CI workflow | Локальные тесты; CI — post-MVP |
| `duration` = календарные дни, не рабочие | Схема говорит «рабочие дни», `schedule.py` использует `timedelta`; выходные не учитываются |
| `project_start_date` по умолчанию = `date.today()` | Seed/import недетерминированны между днями |
| PostgreSQL обязателен при старте, но не используется API | Engine создаётся в `db/session.py`, routes stateless |
| Нет лимита размера Excel-загрузки | `file.read()` без cap в `plan.py` |
| Нет ограничений на `ChatRequest.message` / размер плана | Риск token blow-up; принят для demo |
| Смешение языков в ошибках API | OpenRouter config — EN (`"OpenRouter API key is not configured."`), остальное — RU |

## Технический долг — Backend

### Дублирование логики

- **Валидация задач** — `app/backend/app/schemas/plan.py` → `services/schedule.py` → `services/excel.py` → `mcp_server/tools.py`
- **Dispatch agent-действий** — одинаковый `if/elif` на 9 actions в `validate_agent_payload` (`schemas/agent.py`) и `apply_agent_command` (`mcp_server/tools.py`)
- **Двойная валидация agent payload** — в `services/agent.py` и снова в `apply_agent_command`
- **Дублированный Excel error message** — в `services/excel.py` и broad `except Exception` в route

### Реализация

- **Рабочие vs календарные дни** — `duration` в схеме описан как «рабочие дни», реализация — `timedelta(days=...)`
- **Excel import пересоздаёт ID** — всегда `task-1`, `task-2`, … (`services/excel.py`); ID из предыдущего export теряются
- **Excel export молча отбрасывает неизвестные predecessor ID** — data loss вместо ошибки
- **Жёстко зашитые русские колонки** в `services/excel.py`
- **`add_dependency` без ранней проверки циклов** — цикл ловится только при recalculate

## Технический долг — Тесты и CI

### Frontend

- Нет GitHub Actions workflow для frontend (`npm run test:run`, `oxlint`)
- Нет coverage threshold (в отличие от backend 85%)
- Нет E2E (Playwright/Cypress)

## Что не хватает для «настоящего» продакшена

### Блокеры

1. **Авторизация и изоляция проектов** (multi-tenant)
2. **Персистентность планов** в PostgreSQL (ORM-модели + Alembic-миграции + API)
3. **HTTPS + reverse proxy** (nginx/traefik) перед frontend/backend
4. **Rate limiting** и лимиты на chat / размер плана
5. **Секреты вне git** (env / secrets manager)

### Улучшения

- История чата и undo/redo (версионирование плана)
- Confirmation для опасных операций (`delete_task`, массовые изменения)
- Отдельный MCP server process (FastMCP / MCP SDK)
- OpenRouter retry/fallback и offline-сообщение
- Аудит действий AI-агента (логирование action + payload)
- Мониторинг (latency, ошибки OpenRouter)
- E2E-тесты chat flow (frontend + backend)
- Frontend CI workflow
- Миграции при старте backend-контейнера
- Health check с проверкой DB
- Согласование рабочих/календарных дней в schedule engine
- OpenAPI codegen для frontend types
- Удаление dead code (CSS, unused API exports)

## Риски текущего деплоя

| Риск | Влияние |
|------|---------|
| Зависимость от OpenRouter | Чат недоступен при сбое/лимите |
| Нет auth | Любой в сети может вызывать API |
| Потеря плана при refresh | Потеря несохранённых правок |
| Ошибки LLM (неверный action) | Некорректное изменение плана |
| Стоимость OpenRouter | Расход токенов |
| CORS и домен деплоя | Запросы с неразрешённого origin заблокированы |
| Hardcoded DB credentials в compose | Небезопасно для публичного деплоя |
| Blocking sync в async routes | Деградация под нагрузкой |
| Недетерминированные даты seed | Разный результат по дням |
| Excel ID reassignment | Потеря ID при re-import |
| Prompt injection / большой план в chat | Расход токенов, деградация ответа |

## Порядок закрытия (post-MVP phases)

```mermaid
flowchart TD
  P0["Phase 0: Deploy MVP\nDocker Compose + docs"]
  P1["Phase 1: Persistence\nORM + Alembic + API"]
  P2["Phase 2: Security\nAuth + HTTPS + rate limits"]
  P3["Phase 3: Reliability\nMonitoring + retry + health"]
  P4["Phase 4: UX depth\nUndo + confirm + chat history"]
  P5["Phase 5: Platform\nMCP server + e2e + frontend CI"]

  P0 --> P1 --> P2 --> P3
  P1 --> P4
  P2 --> P4
  P3 --> P5
```

### Phase 0 — Deploy MVP (текущий этап)

- Docker Compose из корня, документация
- Деплой во внутреннюю сеть
- Демо-видео (`docs/demo.mp4`) и пример Excel (`examples/sample_plan.xlsx`) в репозитории

### Phase 1 — Persistence

- ORM-модели проекта и плана
- Первая Alembic-миграция
- API: сохранение/загрузка плана из PostgreSQL

### Phase 2 — Security

- Авторизация (JWT / OAuth / corporate SSO)
- HTTPS через reverse proxy
- Rate limiting на `/api/plan/chat`
- Лимиты на размер плана и `ChatRequest.message`
- Upload size limit для Excel

### Phase 3 — Reliability

- Health check с проверкой DB и опционально OpenRouter
- Retry/fallback для OpenRouter
- Мониторинг и алерты (ошибки, latency)
- Аудит-лог действий агента

### Phase 4 — UX depth

- История изменений плана (undo/redo)
- Хранение истории чата
- Confirmation step для опасных операций

### Phase 5 — Platform

- Полноценный отдельный MCP server process (FastMCP)
- E2E-тесты chat flow
- Frontend CI workflow в GitHub Actions

## Чеклист деплоя MVP

1. `cp local/db/.env.example local/db/.env`
2. `cp app/backend/.env.example app/backend/.env` и указать `OPENROUTER_API_KEY`
3. `docker compose -f docker-compose.yaml up --build -d`
4. Проверить:
   - http://localhost:8080 — frontend
   - http://localhost:8000/health — backend
   - http://localhost:8000/docs — Swagger
5. Smoke: загрузить seed → отправить команду в чат → export Excel

Остановка:

```bash
docker compose -f docker-compose.yaml down
```

Данные PostgreSQL сохраняются в `local/db/data/`.
