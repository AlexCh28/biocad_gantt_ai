from datetime import date

from pydantic import BaseModel, Field


class Task(BaseModel):
    id: str = Field(description="Уникальный идентификатор задачи")
    name: str = Field(description="Название задачи")
    description: str | None = Field(default=None, description="Описание задачи")
    assignee: str | None = Field(default=None, description="Исполнитель")
    duration: int = Field(gt=0, description="Длительность в рабочих днях")
    predecessors: list[str] = Field(
        default_factory=list,
        description="ID задач-предшественников",
    )
    start_offset_days: int = Field(
        default=0,
        description="Смещение старта относительно предшественников (в днях)",
    )
    start_date: date | None = Field(default=None, description="Дата начала (после пересчёта)")
    end_date: date | None = Field(default=None, description="Дата окончания (после пересчёта)")


class Plan(BaseModel):
    tasks: list[Task] = Field(description="Список задач плана")


class RecalculatePlanRequest(BaseModel):
    tasks: list[Task] = Field(description="Задачи для пересчёта дат")
    project_start_date: date | None = Field(
        default=None,
        description="Дата начала проекта; если не указана, используются смещения задач",
    )


class RecalculatePlanResponse(BaseModel):
    tasks: list[Task] = Field(description="Задачи с пересчитанными датами")


class ChatRequest(BaseModel):
    message: str = Field(description="Команда пользователя на естественном языке")
    tasks: list[Task] = Field(description="Текущее состояние плана")


class ChatResponse(BaseModel):
    assistant_message: str = Field(description="Ответ AI-ассистента")
    tasks: list[Task] = Field(description="Обновлённый план после применения команды")
