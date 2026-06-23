# BIOCAD Gantt AI — Frontend

Frontend на React + TypeScript + Vite для AI-native планировщика Ганта.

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
