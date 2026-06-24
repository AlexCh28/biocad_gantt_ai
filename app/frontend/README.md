# BIOCAD Gantt AI — Frontend

Frontend на React + TypeScript + Vite для AI-native планировщика Ганта.

## Структура проекта

В репозитории отслеживается **25 файлов**; локально также могут появляться артефакты сборки и конфигурации, которые Git игнорирует (см. `.gitignore`).

**Статус в Git:**

- **Да** — файл в индексе Git
- **Нет** — игнорируется `.gitignore` или ещё не создан
- **Шаблон** — отслеживается, но не используется в текущем коде (остаток scaffold Vite)

### Корень `app/frontend/`

| Файл | Назначение | Git |
|------|------------|-----|
| `README.md` | Документация frontend | Да |
| `package.json` | Манифест npm: скрипты (`dev`, `build`, `lint`, `preview`) и зависимости | Да |
| `package-lock.json` | Фиксация версий зависимостей для воспроизводимых установок | Да |
| `index.html` | HTML-оболочка Vite: `#root`, подключение `/src/main.tsx`, favicon | Да |
| `vite.config.ts` | Конфигурация Vite (плагин React) | Да |
| `tsconfig.json` | Корневой TypeScript project references | Да |
| `tsconfig.app.json` | TS-настройки для исходников в `src/` | Да |
| `tsconfig.node.json` | TS-настройки для Node-скриптов (`vite.config.ts`) | Да |
| `.env.example` | Шаблон переменных окружения (`VITE_API_BASE_URL`) | Да |
| `.gitignore` | Правила игнорирования для Git | Да |
| `.oxlintrc.json` | Конфигурация линтера oxlint (React/TS правила) | Да |

### `public/` — статика

| Файл | Назначение | Git |
|------|------------|-----|
| `public/favicon.svg` | Иконка вкладки (ссылка в `index.html`) | Да |
| `public/icons.svg` | SVG-спрайт иконок из шаблона Vite | Шаблон |

### `src/` — исходный код

| Файл | Назначение | Git |
|------|------------|-----|
| `src/main.tsx` | Точка входа React: монтирование `<App />` в `#root` | Да |
| `src/App.tsx` | Корневой layout: Gantt (70%) + Chat (30%) | Да |
| `src/styles/app.css` | Активные стили layout и панелей | Да |
| `src/index.css` | Глобальные стили из шаблона Vite | Шаблон |
| `src/App.css` | Стили welcome-страницы Vite | Шаблон |
| `src/components/GanttView/GanttView.tsx` | Заглушка диаграммы Ганта (`@svar-ui/react-gantt`) | Да |
| `src/components/ChatPanel/ChatPanel.tsx` | Заглушка AI-чата для редактирования плана | Да |
| `src/api/.gitkeep` | Placeholder для будущего HTTP-клиента к backend | Да |
| `src/types/.gitkeep` | Placeholder для общих TypeScript-типов | Да |
| `src/assets/hero.png` | Декоративное изображение из шаблона Vite | Шаблон |
| `src/assets/react.svg` | Логотип React из шаблона | Шаблон |
| `src/assets/vite.svg` | Логотип Vite из шаблона | Шаблон |

### Не отслеживается Git

| Путь | Назначение |
|------|------------|
| `.env` | Локальные секреты/URL (копируется из `.env.example`) |
| `node_modules/` | Установленные npm-зависимости |
| `dist/` | Результат `npm run build` |
| `.vite/` | Кэш dev-сервера Vite |
| `.run/` | Логи/PID локального запуска IDE |
| `coverage/` | Отчёты покрытия тестов (зарезервировано) |
| `*.log` | Лог-файлы |

### Поток загрузки

```mermaid
flowchart TD
  indexHtml[index.html] --> mainTsx[main.tsx]
  mainTsx --> appTsx[App.tsx]
  appTsx --> ganttView[GanttView.tsx]
  appTsx --> chatPanel[ChatPanel.tsx]
  appTsx --> appCss[styles/app.css]
  ganttView --> svarGantt["@svar-ui/react-gantt CSS"]
```

Файлы-шаблон (`index.css`, `App.css`, `src/assets/*`, `icons.svg`) можно удалить при рефакторинге — в текущем коде они не импортируются.

## Настройка

```bash
cp .env.example .env
npm install
```

## Локальный запуск

```bash
npm run dev
```

Откройте http://localhost:5173

## Окружение

Frontend читает конфигурацию из `app/frontend/.env`. Доступные переменные — в `.env.example`.

## Зависимости

- [@svar-ui/react-gantt](https://www.npmjs.com/package/@svar-ui/react-gantt) — компонент диаграммы Ганта (на текущем этапе — заглушка)
