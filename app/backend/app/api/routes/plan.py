import json
from pathlib import Path

from fastapi import APIRouter, File, HTTPException, UploadFile
from fastapi.responses import Response

from app.api.openapi import (
    CHAT_RESPONSES,
    EXPORT_EXCEL_RESPONSES,
    PLAN_READ_RESPONSES,
    PLAN_WRITE_RESPONSES,
    XLSX_MEDIA_TYPE,
)
from app.llm.openrouter import OpenRouterAPIError, OpenRouterNotConfiguredError
from app.schemas.plan import (
    ChatRequest,
    ChatResponse,
    Plan,
    RecalculatePlanRequest,
    RecalculatePlanResponse,
    Task,
)
from app.services.agent import handle_chat_message
from app.services.excel import export_tasks_to_excel, import_tasks_from_excel
from app.services.schedule import ensure_scheduled_tasks, recalculate_schedule

router = APIRouter(prefix="/api/plan", tags=["plan"])

SEED_PATH = Path(__file__).resolve().parents[2] / "seed" / "tasks.json"


def _load_seed_tasks() -> list[Task]:
    with SEED_PATH.open(encoding="utf-8") as seed_file:
        raw_tasks = json.load(seed_file)
    return [Task.model_validate(task) for task in raw_tasks]


def _handle_schedule_error(error: ValueError) -> None:
    raise HTTPException(status_code=400, detail=str(error)) from error


@router.get(
    "/seed",
    response_model=Plan,
    summary="Получить seed-план",
    description="Возвращает демонстрационный план из `app/seed/tasks.json` с пересчитанными датами.",
    responses=PLAN_READ_RESPONSES,
)
async def get_seed_plan() -> Plan:
    try:
        tasks = recalculate_schedule(_load_seed_tasks())
    except ValueError as error:
        _handle_schedule_error(error)
    return Plan(tasks=tasks)


@router.post(
    "/recalculate",
    response_model=RecalculatePlanResponse,
    summary="Пересчитать даты плана",
    description="Пересчитывает `start_date` и `end_date` задач по зависимостям и опциональной дате начала проекта.",
    responses=PLAN_WRITE_RESPONSES,
)
async def recalculate_plan(
    request: RecalculatePlanRequest,
) -> RecalculatePlanResponse:
    try:
        tasks = recalculate_schedule(request.tasks, request.project_start_date)
    except ValueError as error:
        _handle_schedule_error(error)
    return RecalculatePlanResponse(tasks=tasks)


@router.post(
    "/import-excel",
    response_model=Plan,
    summary="Импорт плана из Excel",
    description="Загружает `.xlsx` файл (multipart `file`) и возвращает план с пересчитанными датами.",
    responses=PLAN_WRITE_RESPONSES,
)
async def import_excel(file: UploadFile = File(...)) -> Plan:
    if not file.filename or not file.filename.lower().endswith(".xlsx"):
        raise HTTPException(status_code=400, detail="Поддерживаются только файлы .xlsx")

    file_bytes = await file.read()
    try:
        tasks = import_tasks_from_excel(file_bytes)
        tasks = recalculate_schedule(tasks)
    except ValueError as error:
        _handle_schedule_error(error)
    except Exception as error:
        raise HTTPException(
            status_code=400,
            detail="Не удалось прочитать файл Excel. Убедитесь, что это корректный .xlsx.",
        ) from error
    return Plan(tasks=tasks)


@router.post(
    "/export-excel",
    response_class=Response,
    response_model=None,
    summary="Экспорт плана в Excel",
    description="Принимает план в JSON и возвращает бинарный `.xlsx` файл.",
    responses=EXPORT_EXCEL_RESPONSES,
)
async def export_excel(plan: Plan) -> Response:
    try:
        tasks = ensure_scheduled_tasks(plan.tasks)
        file_bytes = export_tasks_to_excel(tasks)
    except ValueError as error:
        _handle_schedule_error(error)

    return Response(
        content=file_bytes,
        media_type=XLSX_MEDIA_TYPE,
        headers={"Content-Disposition": 'attachment; filename="gantt-plan.xlsx"'},
    )


@router.post(
    "/chat",
    response_model=ChatResponse,
    summary="AI-чат для редактирования плана",
    description="Принимает команду на естественном языке и текущий план; возвращает ответ ассистента и обновлённые задачи.",
    responses=CHAT_RESPONSES,
)
async def chat(request: ChatRequest) -> ChatResponse:
    try:
        return await handle_chat_message(request.message, request.tasks)
    except ValueError as error:
        _handle_schedule_error(error)
    except OpenRouterNotConfiguredError as error:
        raise HTTPException(
            status_code=500,
            detail="OpenRouter API key is not configured.",
        ) from error
    except OpenRouterAPIError as error:
        raise HTTPException(
            status_code=502,
            detail="Ошибка при обращении к LLM-провайдеру.",
        ) from error
