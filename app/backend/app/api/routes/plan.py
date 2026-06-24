import json
from pathlib import Path

from fastapi import APIRouter, File, HTTPException, UploadFile
from fastapi.responses import Response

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


@router.get("/seed", response_model=Plan)
async def get_seed_plan() -> Plan:
    try:
        tasks = recalculate_schedule(_load_seed_tasks())
    except ValueError as error:
        _handle_schedule_error(error)
    return Plan(tasks=tasks)


@router.post("/recalculate", response_model=RecalculatePlanResponse)
async def recalculate_plan(
    request: RecalculatePlanRequest,
) -> RecalculatePlanResponse:
    try:
        tasks = recalculate_schedule(request.tasks, request.project_start_date)
    except ValueError as error:
        _handle_schedule_error(error)
    return RecalculatePlanResponse(tasks=tasks)


@router.post("/import-excel", response_model=Plan)
async def import_excel(file: UploadFile = File(...)) -> Plan:
    if not file.filename or not file.filename.lower().endswith(".xlsx"):
        raise HTTPException(status_code=400, detail="Поддерживаются только файлы .xlsx")

    file_bytes = await file.read()
    try:
        tasks = import_tasks_from_excel(file_bytes)
        tasks = recalculate_schedule(tasks)
    except ValueError as error:
        _handle_schedule_error(error)
    return Plan(tasks=tasks)


@router.post("/export-excel")
async def export_excel(plan: Plan) -> Response:
    try:
        tasks = ensure_scheduled_tasks(plan.tasks)
        file_bytes = export_tasks_to_excel(tasks)
    except ValueError as error:
        _handle_schedule_error(error)

    return Response(
        content=file_bytes,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": 'attachment; filename="gantt-plan.xlsx"'},
    )


@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest) -> ChatResponse:
    try:
        return await handle_chat_message(request.message, request.tasks)
    except ValueError as error:
        _handle_schedule_error(error)
    except OpenRouterNotConfiguredError as error:
        raise HTTPException(status_code=503, detail=str(error)) from error
    except OpenRouterAPIError as error:
        raise HTTPException(status_code=502, detail=str(error)) from error
