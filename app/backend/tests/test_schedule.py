from datetime import date, timedelta

import pytest

from app.services.schedule import (
    ensure_scheduled_tasks,
    is_schedule_consistent,
    recalculate_schedule,
)
from app.schemas.plan import Task
from tests.conftest import make_task


def test_recalculate_schedule_empty_list() -> None:
    assert recalculate_schedule([]) == []


def test_recalculate_schedule_linear_chain(project_start: date, sample_tasks: list) -> None:
    result = recalculate_schedule(sample_tasks, project_start)

    assert result[0].start_date == project_start
    assert result[0].end_date == project_start + timedelta(days=2)
    assert result[1].start_date == result[0].end_date
    assert result[1].end_date == result[1].start_date + timedelta(days=3)
    assert result[2].start_date == result[1].end_date
    assert result[2].end_date == result[2].start_date + timedelta(days=1)


def test_recalculate_schedule_parallel_branches(project_start: date) -> None:
    tasks = [
        make_task("task-root", "Корень", 2),
        make_task("task-left", "Левая", 3, predecessors=["task-root"]),
        make_task("task-right", "Правая", 4, predecessors=["task-root"]),
    ]

    result = recalculate_schedule(tasks, project_start)
    root_end = project_start + timedelta(days=2)

    assert result[1].start_date == root_end
    assert result[2].start_date == root_end


def test_recalculate_schedule_multiple_predecessors(project_start: date) -> None:
    tasks = [
        make_task("task-a", "A", 2),
        make_task("task-b", "B", 3),
        make_task("task-c", "C", 1, predecessors=["task-a", "task-b"]),
    ]

    result = recalculate_schedule(tasks, project_start)
    task_by_id = {task.id: task for task in result}

    assert task_by_id["task-c"].start_date == max(
        task_by_id["task-a"].end_date,
        task_by_id["task-b"].end_date,
    )


def test_recalculate_schedule_preserves_order(project_start: date) -> None:
    tasks = [
        make_task("task-z", "Z", 1),
        make_task("task-a", "A", 2),
        make_task("task-m", "M", 3),
    ]

    result = recalculate_schedule(tasks, project_start)

    assert [task.id for task in result] == ["task-z", "task-a", "task-m"]


def test_recalculate_schedule_rejects_empty_id(project_start: date) -> None:
    tasks = [make_task("  ", "Задача", 1)]

    with pytest.raises(ValueError, match="Идентификатор задачи не может быть пустым"):
        recalculate_schedule(tasks, project_start)


def test_recalculate_schedule_rejects_empty_name(project_start: date) -> None:
    tasks = [make_task("task-1", "  ", 1)]

    with pytest.raises(ValueError, match="Название задачи не может быть пустым"):
        recalculate_schedule(tasks, project_start)


def test_recalculate_schedule_rejects_non_positive_duration(project_start: date) -> None:
    tasks = [Task.model_construct(id="task-1", name="Задача", duration=0, predecessors=[])]

    with pytest.raises(ValueError, match="должна быть больше нуля"):
        recalculate_schedule(tasks, project_start)


def test_recalculate_schedule_rejects_duplicate_id(project_start: date) -> None:
    tasks = [
        make_task("task-1", "Первая", 1),
        make_task("task-1", "Вторая", 2),
    ]

    with pytest.raises(ValueError, match="Дублирующийся идентификатор задачи"):
        recalculate_schedule(tasks, project_start)


def test_recalculate_schedule_rejects_unknown_predecessor(project_start: date) -> None:
    tasks = [make_task("task-1", "Задача", 1, predecessors=["missing"])]

    with pytest.raises(ValueError, match="неизвестного предшественника"):
        recalculate_schedule(tasks, project_start)


def test_recalculate_schedule_rejects_cycle(project_start: date) -> None:
    tasks = [
        make_task("task-a", "A", 1, predecessors=["task-b"]),
        make_task("task-b", "B", 1, predecessors=["task-a"]),
    ]

    with pytest.raises(ValueError, match="циклическая зависимость"):
        recalculate_schedule(tasks, project_start)


def test_is_schedule_consistent_empty_list() -> None:
    assert is_schedule_consistent([]) is True


def test_is_schedule_consistent_valid_plan(project_start: date, sample_tasks: list) -> None:
    scheduled = recalculate_schedule(sample_tasks, project_start)

    assert is_schedule_consistent(scheduled) is True


def test_is_schedule_consistent_missing_dates() -> None:
    tasks = [make_task("task-1", "Задача", 2)]

    assert is_schedule_consistent(tasks) is False


def test_is_schedule_consistent_wrong_end_date(project_start: date) -> None:
    tasks = [
        make_task(
            "task-1",
            "Задача",
            2,
            start_date=project_start,
            end_date=project_start + timedelta(days=5),
        )
    ]

    assert is_schedule_consistent(tasks) is False


def test_is_schedule_consistent_start_before_predecessor_end(project_start: date) -> None:
    predecessor_end = project_start + timedelta(days=2)
    tasks = [
        make_task(
            "task-1",
            "Предшественник",
            2,
            start_date=project_start,
            end_date=predecessor_end,
        ),
        make_task(
            "task-2",
            "Зависимая",
            1,
            predecessors=["task-1"],
            start_date=project_start,
            end_date=project_start + timedelta(days=1),
        ),
    ]

    assert is_schedule_consistent(tasks) is False


def test_is_schedule_consistent_multiple_root_start_dates(project_start: date) -> None:
    other_start = project_start + timedelta(days=1)
    tasks = [
        make_task(
            "task-1",
            "Первая",
            1,
            start_date=project_start,
            end_date=project_start + timedelta(days=1),
        ),
        make_task(
            "task-2",
            "Вторая",
            1,
            start_date=other_start,
            end_date=other_start + timedelta(days=1),
        ),
    ]

    assert is_schedule_consistent(tasks) is False


def test_ensure_scheduled_tasks_returns_consistent_plan_unchanged(
    project_start: date,
    sample_tasks: list,
) -> None:
    scheduled = recalculate_schedule(sample_tasks, project_start)

    result = ensure_scheduled_tasks(scheduled, project_start)

    assert result is scheduled


def test_ensure_scheduled_tasks_recalculates_missing_dates(
    project_start: date,
    sample_tasks: list,
) -> None:
    result = ensure_scheduled_tasks(sample_tasks, project_start)

    assert all(task.start_date is not None and task.end_date is not None for task in result)
    assert result[0].start_date == project_start


def test_ensure_scheduled_tasks_uses_min_root_start_as_anchor() -> None:
    anchor = date(2026, 3, 1)
    later = date(2026, 3, 5)
    tasks = [
        make_task("task-1", "Первая", 2, start_date=anchor, end_date=anchor + timedelta(days=2)),
        make_task("task-2", "Вторая", 1, start_date=later, end_date=later + timedelta(days=1)),
        make_task("task-3", "Третья", 1, predecessors=["task-1"]),
    ]

    result = ensure_scheduled_tasks(tasks)

    assert result[0].start_date == anchor
    assert result[1].start_date == anchor
    assert result[2].start_date == anchor + timedelta(days=2)


def test_recalculate_schedule_with_offset(project_start: date) -> None:
    tasks = [
        make_task("task-1", "Root", 2, start_offset_days=2),
        make_task("task-2", "Child", 3, predecessors=["task-1"], start_offset_days=1),
    ]

    result = recalculate_schedule(tasks, project_start)

    assert result[0].start_date == project_start + timedelta(days=2)
    assert result[0].end_date == project_start + timedelta(days=4)
    assert result[1].start_date == result[0].end_date + timedelta(days=1)
    assert result[1].end_date == result[1].start_date + timedelta(days=3)


def test_is_schedule_consistent_false_when_predecessor_end_missing() -> None:
    tasks = [
        make_task("task-1", "A", 2, start_date=date(2026, 1, 6), end_date=date(2026, 1, 8)),
        make_task("task-2", "B", 1, predecessors=["task-1"]),
    ]
    assert is_schedule_consistent(tasks) is False
