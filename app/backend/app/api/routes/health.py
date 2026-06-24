from fastapi import APIRouter
from pydantic import BaseModel, Field

router = APIRouter(tags=["health"])


class HealthResponse(BaseModel):
    status: str = Field(description="Статус сервиса")


@router.get(
    "/health",
    response_model=HealthResponse,
    summary="Проверка работоспособности",
    description="Возвращает статус backend-сервиса.",
)
async def health() -> HealthResponse:
    return HealthResponse(status="ok")
