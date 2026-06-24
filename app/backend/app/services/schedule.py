from collections import deque
from datetime import date, timedelta

from app.schemas.plan import Task


def recalculate_schedule(
    tasks: list[Task],
    project_start_date: date | None = None,
) -> list[Task]:
    if not tasks:
        return []

    start_date = project_start_date or date.today()
    task_by_id: dict[str, Task] = {}
    seen_ids: set[str] = set()

    for task in tasks:
        if not task.id.strip():
            raise ValueError("Идентификатор задачи не может быть пустым")
        if not task.name.strip():
            raise ValueError("Название задачи не может быть пустым")
        if task.duration <= 0:
            raise ValueError(f"Длительность задачи {task.id} должна быть больше нуля")
        if task.id in seen_ids:
            raise ValueError(f"Дублирующийся идентификатор задачи: {task.id}")
        seen_ids.add(task.id)
        task_by_id[task.id] = task

    for task in tasks:
        for predecessor_id in task.predecessors:
            if predecessor_id not in task_by_id:
                raise ValueError(
                    f"Задача {task.id} ссылается на неизвестного предшественника: {predecessor_id}"
                )

    in_degree = {task.id: 0 for task in tasks}
    successors: dict[str, list[str]] = {task.id: [] for task in tasks}

    for task in tasks:
        for predecessor_id in task.predecessors:
            in_degree[task.id] += 1
            successors[predecessor_id].append(task.id)

    queue = deque(task_id for task_id, degree in in_degree.items() if degree == 0)
    topo_order: list[str] = []

    while queue:
        current_id = queue.popleft()
        topo_order.append(current_id)
        for successor_id in successors[current_id]:
            in_degree[successor_id] -= 1
            if in_degree[successor_id] == 0:
                queue.append(successor_id)

    if len(topo_order) != len(tasks):
        raise ValueError("Обнаружена циклическая зависимость")

    scheduled: dict[str, Task] = {}

    for task_id in topo_order:
        task = task_by_id[task_id]
        if task.predecessors:
            predecessor_ends = [
                scheduled[predecessor_id].end_date
                for predecessor_id in task.predecessors
            ]
            base_start = max(end for end in predecessor_ends if end is not None)
        else:
            base_start = start_date

        task_start = base_start + timedelta(days=task.start_offset_days)
        task_end = task_start + timedelta(days=task.duration)
        scheduled[task_id] = task.model_copy(
            update={"start_date": task_start, "end_date": task_end}
        )

    return [scheduled[task.id] for task in tasks]


def is_schedule_consistent(tasks: list[Task]) -> bool:
    if not tasks:
        return True

    if any(task.start_date is None or task.end_date is None for task in tasks):
        return False

    task_by_id = {task.id: task for task in tasks}
    root_starts: set[date] = set()

    for task in tasks:
        if task.end_date != task.start_date + timedelta(days=task.duration):
            return False

        if task.predecessors:
            predecessor_ends = [
                task_by_id[predecessor_id].end_date
                for predecessor_id in task.predecessors
            ]
            if any(end is None for end in predecessor_ends):
                return False
            base_start = max(predecessor_ends)
            if task.start_date != base_start + timedelta(days=task.start_offset_days):
                return False
        elif task.start_date is not None:
            root_starts.add(task.start_date - timedelta(days=task.start_offset_days))

    return len(root_starts) <= 1


def _infer_project_start_date(tasks: list[Task]) -> date | None:
    root_starts = [
        task.start_date - timedelta(days=task.start_offset_days)
        for task in tasks
        if not task.predecessors and task.start_date is not None
    ]
    if not root_starts:
        return None
    return min(root_starts)


def ensure_scheduled_tasks(
    tasks: list[Task],
    project_start_date: date | None = None,
) -> list[Task]:
    if is_schedule_consistent(tasks):
        return tasks
    anchor = project_start_date or _infer_project_start_date(tasks)
    return recalculate_schedule(tasks, anchor)
