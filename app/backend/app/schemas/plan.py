from datetime import date

from pydantic import BaseModel, Field


class Task(BaseModel):
    id: str
    name: str
    description: str | None = None
    assignee: str | None = None
    duration: int = Field(gt=0)
    predecessors: list[str] = Field(default_factory=list)
    start_offset_days: int = 0
    start_date: date | None = None
    end_date: date | None = None


class Plan(BaseModel):
    tasks: list[Task]


class RecalculatePlanRequest(BaseModel):
    tasks: list[Task]
    project_start_date: date | None = None


class RecalculatePlanResponse(BaseModel):
    tasks: list[Task]


class ChatRequest(BaseModel):
    message: str
    tasks: list[Task]


class ChatResponse(BaseModel):
    assistant_message: str
    tasks: list[Task]
