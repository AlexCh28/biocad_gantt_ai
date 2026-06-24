from typing import Any, Literal

from pydantic import BaseModel, Field


AgentAction = Literal[
    "add_task",
    "update_task",
    "move_task",
    "change_assignee",
    "change_duration",
    "add_dependency",
    "remove_dependency",
    "delete_task",
    "noop",
]


class AgentCommand(BaseModel):
    action: AgentAction
    payload: dict[str, Any] = Field(default_factory=dict)
    assistant_message: str


class AddTaskPayload(BaseModel):
    name: str
    description: str | None = None
    duration: int = Field(gt=0)
    assignee: str | None = None
    predecessors: list[str] = Field(default_factory=list)


class UpdateTaskPayload(BaseModel):
    task_id: str
    name: str | None = None
    description: str | None = None
    assignee: str | None = None
    duration: int | None = Field(default=None, gt=0)
    predecessors: list[str] | None = None


class MoveTaskPayload(BaseModel):
    task_id: str
    offset_days: int


class ChangeAssigneePayload(BaseModel):
    task_id: str
    assignee: str


class ChangeDurationPayload(BaseModel):
    task_id: str
    duration: int = Field(gt=0)


class DependencyPayload(BaseModel):
    task_id: str
    predecessor_id: str


class DeleteTaskPayload(BaseModel):
    task_id: str


def validate_agent_payload(action: AgentAction, payload: dict[str, Any]) -> BaseModel | None:
    if action == "noop":
        return None
    if action == "add_task":
        return AddTaskPayload.model_validate(payload)
    if action == "update_task":
        return UpdateTaskPayload.model_validate(payload)
    if action == "move_task":
        return MoveTaskPayload.model_validate(payload)
    if action == "change_assignee":
        return ChangeAssigneePayload.model_validate(payload)
    if action == "change_duration":
        return ChangeDurationPayload.model_validate(payload)
    if action == "add_dependency":
        return DependencyPayload.model_validate(payload)
    if action == "remove_dependency":
        return DependencyPayload.model_validate(payload)
    if action == "delete_task":
        return DeleteTaskPayload.model_validate(payload)
    raise ValueError(f"ИИ вернул неизвестное действие: {action}.")
