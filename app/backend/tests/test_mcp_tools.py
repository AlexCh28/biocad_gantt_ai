from datetime import date, timedelta

import pytest

from app.mcp_server.tools import (
    _next_task_id,
    add_dependency,
    add_task,
    apply_agent_command,
    change_assignee,
    change_duration,
    delete_task,
    get_current_plan,
    move_task,
    recalculate_plan,
    remove_dependency,
    update_task,
    validate_plan,
)
from app.schemas.agent import AgentCommand
from app.schemas.plan import Task
from tests.conftest import make_task, project_start


@pytest.fixture
def base_tasks(project_start: date) -> list[Task]:
    from app.services.schedule import recalculate_schedule

    tasks = [
        make_task("task-1", "Задача 1", 2),
        make_task("task-2", "Задача 2", 3, predecessors=["task-1"]),
        make_task("task-3", "Задача 3", 1, predecessors=["task-2"]),
    ]
    return recalculate_schedule(tasks, project_start)


def test_add_task(base_tasks: list[Task]) -> None:
    result = add_task(
        base_tasks,
        {
            "name": "Новая задача",
            "duration": 2,
            "predecessors": ["task-2"],
            "assignee": "Анна",
        },
    )

    assert len(result) == 4
    new_task = result[-1]
    assert new_task.id == "task-4"
    assert new_task.name == "Новая задача"
    assert new_task.assignee == "Анна"
    assert new_task.predecessors == ["task-2"]
    assert new_task.start_date is not None
    assert new_task.end_date is not None


def test_change_assignee(base_tasks: list[Task]) -> None:
    result = change_assignee(
        base_tasks,
        {"task_id": "task-2", "assignee": "Иван"},
    )

    task_by_id = {task.id: task for task in result}
    assert task_by_id["task-2"].assignee == "Иван"


def test_change_duration(base_tasks: list[Task]) -> None:
    result = change_duration(
        base_tasks,
        {"task_id": "task-1", "duration": 5},
    )

    task_by_id = {task.id: task for task in result}
    assert task_by_id["task-1"].duration == 5
    assert task_by_id["task-1"].end_date == task_by_id["task-1"].start_date + timedelta(days=5)


def test_add_dependency(base_tasks: list[Task]) -> None:
    result = add_dependency(
        base_tasks,
        {"task_id": "task-3", "predecessor_id": "task-1"},
    )

    task_by_id = {task.id: task for task in result}
    assert "task-1" in task_by_id["task-3"].predecessors


def test_remove_dependency(base_tasks: list[Task]) -> None:
    result = remove_dependency(
        base_tasks,
        {"task_id": "task-2", "predecessor_id": "task-1"},
    )

    task_by_id = {task.id: task for task in result}
    assert task_by_id["task-2"].predecessors == []


def test_delete_task(base_tasks: list[Task]) -> None:
    result = delete_task(base_tasks, {"task_id": "task-3"})

    assert len(result) == 2
    assert all(task.id != "task-3" for task in result)


def test_delete_task_with_dependents_raises(base_tasks: list[Task]) -> None:
    with pytest.raises(ValueError, match="Нельзя удалить задачу"):
        delete_task(base_tasks, {"task_id": "task-2"})


def test_move_task(base_tasks: list[Task]) -> None:
    original_start = next(task for task in base_tasks if task.id == "task-1").start_date
    result = move_task(base_tasks, {"task_id": "task-1", "offset_days": 2})

    task_by_id = {task.id: task for task in result}
    assert task_by_id["task-1"].start_offset_days == 2
    assert task_by_id["task-1"].start_date == original_start + timedelta(days=2)


def test_unknown_task_raises(base_tasks: list[Task]) -> None:
    with pytest.raises(ValueError, match="Не нашёл задачу"):
        change_assignee(base_tasks, {"task_id": "task-999", "assignee": "Иван"})


def test_unknown_predecessor_raises(base_tasks: list[Task]) -> None:
    with pytest.raises(ValueError, match="Не нашёл задачу-предшественника"):
        add_task(
            base_tasks,
            {
                "name": "Новая",
                "duration": 1,
                "predecessors": ["task-999"],
            },
        )


def test_cyclic_dependency_raises(project_start: date) -> None:
    tasks = [
        make_task("task-a", "A", 1, predecessors=["task-b"]),
        make_task("task-b", "B", 1, predecessors=["task-a"]),
    ]

    with pytest.raises(ValueError, match="циклическая зависимость"):
        add_dependency(tasks, {"task_id": "task-a", "predecessor_id": "task-b"})


def test_get_current_plan_returns_copy(base_tasks: list[Task]) -> None:
    copy = get_current_plan(base_tasks)
    copy[0] = copy[0].model_copy(update={"name": "Changed"})
    assert base_tasks[0].name != "Changed"


def test_update_task_changes_fields(base_tasks: list[Task]) -> None:
    result = update_task(
        base_tasks,
        {
            "task_id": "task-2",
            "name": "Обновлено",
            "description": "Новое описание",
            "predecessors": ["task-1"],
        },
    )
    task_by_id = {task.id: task for task in result}
    assert task_by_id["task-2"].name == "Обновлено"
    assert task_by_id["task-2"].description == "Новое описание"


def test_apply_agent_command_noop(base_tasks: list[Task]) -> None:
    command = AgentCommand(action="noop", payload={}, assistant_message="Ничего не сделано")
    result = apply_agent_command(base_tasks, command)
    assert len(result) == len(base_tasks)
    assert result[0].id == base_tasks[0].id


def test_apply_agent_command_delete_task(base_tasks: list[Task]) -> None:
    command = AgentCommand(
        action="delete_task",
        payload={"task_id": "task-3"},
        assistant_message="Удалено",
    )
    result = apply_agent_command(base_tasks, command)
    assert all(task.id != "task-3" for task in result)


def test_add_dependency_idempotent(base_tasks: list[Task]) -> None:
    first = add_dependency(base_tasks, {"task_id": "task-2", "predecessor_id": "task-1"})
    task_by_id = {task.id: task for task in first}
    assert task_by_id["task-2"].predecessors.count("task-1") == 1

    second = add_dependency(first, {"task_id": "task-2", "predecessor_id": "task-1"})
    task_by_id = {task.id: task for task in second}
    assert task_by_id["task-2"].predecessors.count("task-1") == 1


def test_remove_dependency_missing_predecessor(base_tasks: list[Task]) -> None:
    with pytest.raises(ValueError, match="Не нашёл задачу-предшественника"):
        remove_dependency(base_tasks, {"task_id": "task-2", "predecessor_id": "task-3"})


def test_validate_plan_does_not_raise(base_tasks: list[Task]) -> None:
    validate_plan(base_tasks)


def test_recalculate_plan_with_project_start(project_start: date, base_tasks: list[Task]) -> None:
    result = recalculate_plan(base_tasks, project_start)
    assert result[0].start_date == project_start


def test_next_task_id_with_non_standard_ids() -> None:
    tasks = [
        make_task("custom-a", "A", 1),
        make_task("task-5", "B", 1),
    ]
    assert _next_task_id(tasks) == "task-6"
