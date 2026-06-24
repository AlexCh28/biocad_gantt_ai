# BIOCAD Gantt AI — Frontend

Frontend на React + TypeScript + Vite для AI-native планировщика Ганта.

## Реализованный этап

- при открытии страницы загружается seed-план с backend (`GET /api/plan/seed`);
- отображается базовая диаграмма Ганта (`@svar-ui/react-gantt`) и список задач;
- по клику на задачу открывается модальное окно с деталями задачи;
- кнопки **Upload Excel** и **Export Excel**;
- AI-чат подключён к `/api/plan/chat` (OpenRouter + MCP-compatible tools).

## Архитектура frontend

```text
App.tsx                    # state плана, handlers import/export/chat
├── api/planApi.ts         # HTTP-клиент → backend /api/plan/*
├── utils/ganttMapper.ts   # TaskDto → формат @svar-ui/react-gantt
├── components/GanttView/  # диаграмма, toolbar, список задач
├── components/TaskDetailsModal/
└── components/ChatPanel/  # UI чата → sendChatMessage → /api/plan/chat
```

Общая архитектура приложения: [корневой README](../../README.md#архитектура-приложения).

## Принятые решения

- **Vite + React 19** — быстрая dev-сборка и HMR.
- **Vitest + Testing Library** — unit и component-тесты без браузера.
- **План только в React state** — без localStorage и без записи в БД; при refresh загружается seed.
- **Прямые вызовы backend** — `VITE_API_BASE_URL` задаёт URL API (dev: `localhost:8000`, Docker build: build-arg в compose).

## Структура

```text
src/
├── App.tsx
├── api/planApi.ts
├── types/plan.ts
├── utils/ganttMapper.ts
├── components/
│   ├── GanttView/
│   ├── TaskDetailsModal/
│   └── ChatPanel/
└── styles/app.css
```

## Настройка

```bash
cp .env.example .env
npm install
```

## Локальный запуск

Backend должен быть доступен на `http://localhost:8000` (см. [`app/backend/README.md`](../backend/README.md)).

```bash
npm run dev
```

Откройте http://localhost:5173

Альтернатива из корня репозитория: `./scripts/dev/frontend/up.sh`

## Сборка для Docker

```bash
npm run build
```

В [docker-compose.yaml](../../docker-compose.yaml) frontend собирается с build-arg `VITE_API_BASE_URL` (по умолчанию `http://localhost:8000`). Nginx отдаёт статику на порту 8080.

## Окружение

| Переменная | Default | Назначение |
|------------|---------|------------|
| `VITE_API_BASE_URL` | `http://localhost:8000` | URL backend API |

## API-клиент

`src/api/planApi.ts`:

- `fetchSeedPlan()` — загрузка seed-плана
- `recalculatePlan(tasks, projectStartDate?)` — пересчёт дат
- `importExcel(file)` — импорт `.xlsx`
- `exportExcel(plan)` — экспорт `.xlsx` (возвращает `Blob`)
- `sendChatMessage(message, tasks)` — AI-чат: отправка команды, получение обновлённого плана

## Зависимости

- [@svar-ui/react-gantt](https://www.npmjs.com/package/@svar-ui/react-gantt) — компонент диаграммы Ганта

## Тесты

Стек: Vitest + Testing Library + jsdom.

```bash
npm run test            # watch mode
npm run test:run        # однократный прогон (CI)
npm run test:coverage   # прогон с отчётом о покрытии
```

Отчёт о покрытии выводится в терминал; HTML-версия сохраняется в `coverage/index.html`.

Тестовые файлы:

- `src/utils/ganttMapper.test.ts` — маппинг задач и связей
- `src/locales/ru.test.ts` — русская плюрализация `formatTaskCount`
- `src/api/planApi.test.ts` — HTTP-клиент plan API
- `src/components/ChatPanel/ChatPanel.test.tsx` — UI чата
- `src/components/GanttView/GanttView.test.tsx` — состояния Gantt и toolbar
- `src/App.test.tsx` — интеграция seed/import/export/chat

## ИИ при разработке

При создании frontend использовались Cursor (код, отладка) и ChatGPT (консультации, промпты). Подробнее: [корневой README](../../README.md#использование-ии-ассистентов-при-разработке).

## Дальнейшее развитие

См. [`docs/ROADMAP_TO_PRODUCTION.md`](../../docs/ROADMAP_TO_PRODUCTION.md).
