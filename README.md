# BIOCAD Gantt AI

MVP AI-native Gantt planner: interactive Gantt chart, Excel import/export, and natural-language plan editing via AI chat.

## Stack

- **Frontend:** React, TypeScript, Vite, [@svar-ui/react-gantt](https://www.npmjs.com/package/@svar-ui/react-gantt)
- **Backend:** FastAPI, SQLAlchemy 2.x (async), Alembic, uv
- **Database:** PostgreSQL 16
- **LLM:** OpenRouter API
- **Agent tools:** MCP (Model Context Protocol)

## Project structure

```text
biocad-gantt-ai/
├── README.md
├── docker-compose.yaml
├── .gitignore
├── app/
│   ├── backend/          # FastAPI application
│   └── frontend/         # React + Vite application
├── local/
│   └── db/               # Local PostgreSQL service
│       ├── .env.example
│       ├── .gitignore
│       └── data/         # PostgreSQL data (not in git)
├── docs/
├── examples/
└── scripts/
    ├── dev/              # Local development scripts
    └── prod/             # Production scripts (stubs)
```

## Environment architecture

Each layer has its own `.env` file. They are **not** mixed:

| Layer | Env file | Purpose |
|-------|----------|---------|
| PostgreSQL | `local/db/.env` | Docker container credentials |
| Backend | `app/backend/.env` | FastAPI app, DB URL, OpenRouter |
| Frontend | `app/frontend/.env` | Vite build-time variables |

Copy `.env.example` to `.env` in each directory for local development. Only `.env.example` files are committed to git.

## Local development

### 1. Start PostgreSQL

```bash
./scripts/dev/up.sh
```

PostgreSQL runs in Docker. Data is stored in `local/db/data/`.

### 2. Stop dev infrastructure

```bash
./scripts/dev/down.sh
```

Data in `local/db/data/` is preserved.

### 3. Run backend

```bash
cd app/backend
uv sync
uv run uvicorn app.main:app --reload
```

Health check: http://localhost:8000/health

### 4. Run frontend

```bash
cd app/frontend
npm install
npm run dev
```

Open http://localhost:5173

## Notes

- **LLM integration** will use [OpenRouter](https://openrouter.ai/) (`OPENROUTER_API_KEY` in `app/backend/.env`).
- **Gantt chart** uses `@svar-ui/react-gantt` (stub on this phase).
- **PostgreSQL** for dev is started via Docker Compose; backend and frontend run locally outside Docker for now.
- **Production** scripts in `scripts/prod/` are placeholders; full Docker deployment comes later.

## Roadmap (next phases)

- [ ] Seed/test data for Gantt chart
- [ ] Gantt rendering with `@svar-ui/react-gantt`
- [ ] Excel import
- [ ] Excel export
- [ ] AI chat UI and backend integration
- [ ] MCP tools for plan manipulation
- [ ] OpenRouter LLM integration
- [ ] PostgreSQL persistence (models + migrations)
- [ ] Production deployment (Docker: postgres + backend + frontend)
