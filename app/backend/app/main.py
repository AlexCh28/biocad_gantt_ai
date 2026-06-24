import logging

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.routes.health import router as health_router
from app.api.routes.plan import router as plan_router
from app.core.config import settings

logger = logging.getLogger(__name__)

app = FastAPI(
    title="BIOCAD Gantt AI",
    version="0.1.0",
    description=(
        "API для управления планом-графиком (Gantt): пересчёт дат, "
        "импорт и экспорт Excel, AI-чат для редактирования плана."
    ),
    openapi_tags=[
        {"name": "health", "description": "Проверка работоспособности сервиса"},
        {"name": "plan", "description": "Операции с планом задач"},
    ],
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health_router)
app.include_router(plan_router)


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    logger.exception("Unhandled exception on %s %s", request.method, request.url.path)
    return JSONResponse(
        status_code=500,
        content={"detail": "Внутренняя ошибка сервера."},
    )
