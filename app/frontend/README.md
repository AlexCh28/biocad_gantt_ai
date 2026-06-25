# BIOCAD Gantt AI — Frontend

React + TypeScript + Vite. Обзор проекта: [корневой README](../../README.md).

## Быстрый старт

```bash
cp .env.example .env
npm install
npm run dev
```

→ http://localhost:5173 (backend на :8000)

Альтернатива из корня: `./scripts/dev/frontend/up.sh`

## Окружение

| Переменная | Локально | Docker |
|------------|----------|--------|
| `VITE_API_BASE_URL` | `http://localhost:8000` | пусто — same-origin `/api/*` |

## Команды

| Команда | Назначение |
|---------|------------|
| `npm run dev` / `build` / `preview` | dev-сервер, production build, preview |
| `npm run lint` | oxlint |
| `npm run test` / `test:run` / `test:coverage` | Vitest |

## Тесты

Vitest + Testing Library. CI-прогон: `npm run test:run`.
