# Roadmap to Production

Следующие шаги после MVP AI-чата.

## Agent & MCP

- [ ] Выделить полноценный отдельный MCP server process (FastMCP / MCP SDK)
- [ ] Добавить confirmation step для опасных операций (`delete_task`, массовые изменения)
- [ ] Добавить fallback при недоступности OpenRouter (очередь, retry, offline-сообщение)
- [ ] Добавить лимиты на размер плана (количество задач, длина сообщения)
- [ ] Добавить аудит действий AI-агента (логирование action + payload)
- [ ] Добавить unit-тесты agent service (mock OpenRouter)
- [ ] Добавить e2e-тесты chat flow (frontend + backend)

## Data & persistence

- [ ] Персистентность проектов в PostgreSQL (ORM-модели + Alembic-миграции)
- [ ] История изменений плана (версионирование, undo/redo)
- [ ] Хранение истории чата в БД

## Production

- [ ] Production Docker Compose (postgres + backend + frontend)
- [ ] Авторизация и multi-tenant проекты
- [ ] Мониторинг и алерты (OpenRouter errors, latency)
- [ ] Rate limiting на `/api/plan/chat`
