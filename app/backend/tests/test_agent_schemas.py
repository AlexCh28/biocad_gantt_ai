from typing import cast

import pytest
from pydantic import ValidationError

from app.schemas.agent import (
    AddTaskPayload,
    AgentAction,
    ChangeAssigneePayload,
    ChangeDurationPayload,
    DeleteTaskPayload,
    DependencyPayload,
    MoveTaskPayload,
    UpdateTaskPayload,
    validate_agent_payload,
)


@pytest.mark.parametrize(
    ("action", "payload", "expected_type"),
    [
        ("noop", {}, type(None)),
        (
            "add_task",
            {"name": "Test", "duration": 3, "predecessors": []},
            AddTaskPayload,
        ),
        (
            "update_task",
            {"task_id": "task-1", "name": "New"},
            UpdateTaskPayload,
        ),
        ("move_task", {"task_id": "task-1", "offset_days": 2}, MoveTaskPayload),
        (
            "change_assignee",
            {"task_id": "task-1", "assignee": "Иван"},
            ChangeAssigneePayload,
        ),
        (
            "change_duration",
            {"task_id": "task-1", "duration": 5},
            ChangeDurationPayload,
        ),
        (
            "add_dependency",
            {"task_id": "task-2", "predecessor_id": "task-1"},
            DependencyPayload,
        ),
        (
            "remove_dependency",
            {"task_id": "task-2", "predecessor_id": "task-1"},
            DependencyPayload,
        ),
        ("delete_task", {"task_id": "task-1"}, DeleteTaskPayload),
    ],
)
def test_validate_agent_payload_success(
    action: str,
    payload: dict,
    expected_type: type,
) -> None:
    result = validate_agent_payload(cast(AgentAction, action), payload)
    if expected_type is type(None):
        assert result is None
    else:
        assert isinstance(result, expected_type)


def test_validate_agent_payload_add_task_missing_name() -> None:
    with pytest.raises(ValidationError):
        validate_agent_payload("add_task", {"duration": 3})


def test_validate_agent_payload_invalid_duration() -> None:
    with pytest.raises(ValidationError):
        validate_agent_payload(
            "change_duration",
            {"task_id": "task-1", "duration": 0},
        )


def test_validate_agent_payload_unknown_action() -> None:
    with pytest.raises(ValueError, match="ИИ вернул неизвестное действие"):
        validate_agent_payload(cast(AgentAction, "unknown_action"), {})
