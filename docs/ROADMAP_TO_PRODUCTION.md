# Roadmap to Production

Дорожная карта после MVP AI-чата. Целевой сценарий деплоя: **Docker Compose на одном сервере**, internal/demo MVP.

## Статус MVP (выполнено)

- [x] Plan API: seed, recalculate, import/export Excel
- [x] Schedule engine (зависимости, валидация, пересчёт дат)
- [x] AI chat: OpenRouter + in-process MCP-compatible tools
- [x] Frontend: Gantt, Excel I/O, ChatPanel
- [x] Docker Compose: postgres + backend + frontend
- [x] Backend unit-тесты (порог покрытия 85%), frontend Vitest
- [x] OpenAPI / Swagger (`/docs`)

## Осознанно принятые ограничения MVP

Эти пункты **не блокируют деплой** internal/demo MVP и сняты с активного backlog как осознанные решения:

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
| `scripts/prod/` — legacy-обёртки | Канонический деплой — `docker compose` |
| Chat history только в React state | Потеря при refresh — OK для demo |
| Health check без проверки DB/OpenRouter | Простой liveness для compose |
| Frontend без CI workflow | Локальные тесты; CI — post-MVP |

## Что не хватает для «настоящего» продакшена

### Блокеры при выходе за internal demo

1. **Авторизация и изоляция проектов** (multi-tenant)
2. **Персистентность планов** в PostgreSQL (ORM-модели + Alembic-миграции + API)
3. **HTTPS + reverse proxy** (nginx/traefik) перед frontend/backend
4. **Rate limiting** и лимиты на chat / размер плана
5. **Секреты вне git** (env / secrets manager)

### Улучшения (не блокируют internal demo)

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

## Риски текущего деплоя

| Риск | Влияние | Митигация на demo |
|------|---------|-------------------|
| Зависимость от OpenRouter | Чат недоступен при сбое/лимите | Сообщение 502; Excel/Gantt работают без LLM |
| Нет auth | Любой в сети может вызывать API | Деплой только во внутренней сети / VPN |
| Потеря плана при refresh | Потеря несохранённых правок | Export Excel; persistence — post-MVP |
| Ошибки LLM (неверный action) | Некорректное изменение плана | Валидация на backend; пользователь видит ошибку |
| Стоимость OpenRouter | Расход токенов | Internal demo; лимиты — post-MVP |
| CORS и домен деплоя | Запросы с неразрешённого origin заблокированы | `biocad.alex28.ru` настроен в compose; при смене домена обновить `BACKEND_CORS_ORIGINS` |
| Hardcoded DB credentials в compose | Небезопасно для публичного деплоя | OK для internal; вынести в secrets позже |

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

- Docker Compose из корня, документация, smoke-тесты
- Деплой во внутреннюю сеть
- Демо-видео (`docs/demo.mp4`) и пример Excel (`examples/sample_plan.xlsx`) в репозитории

### Phase 1 — Persistence

- ORM-модели проекта и плана
- Первая Alembic-миграция
- API: сохранение/загрузка плана из PostgreSQL
- `alembic upgrade` при старте backend-контейнера

### Phase 2 — Security

- Авторизация (JWT / OAuth / corporate SSO)
- Multi-tenant изоляция проектов
- HTTPS через reverse proxy
- Rate limiting на `/api/plan/chat`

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

- Полноценный отдельный MCP server process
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
