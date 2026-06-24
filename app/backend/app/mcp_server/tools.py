import re

from datetime import date

from app.schemas.agent import (
    AddTaskPayload,
    AgentCommand,
    ChangeAssigneePayload,
    ChangeDurationPayload,
    DeleteTaskPayload,
    DependencyPayload,
    MoveTaskPayload,
    UpdateTaskPayload,
    validate_agent_payload,
)
from app.schemas.plan import Task
from app.services.schedule import _infer_project_start_date, recalculate_schedule


def get_current_plan(tasks: list[Task]) -> list[Task]:
    return [task.model_copy(deep=True) for task in tasks]


def _next_task_id(tasks: list[Task]) -> str:
    max_number = 0
    for task in tasks:
        match = re.fullmatch(r"task-(\d+)", task.id)
        if match:
            max_number = max(max_number, int(match.group(1)))
    return f"task-{max_number + 1}"


def _task_label(tasks: list[Task], task_id: str) -> str:
    for task in tasks:
        if task.id == task_id:
            return task.name
    return task_id


def _find_task_index(tasks: list[Task], task_id: str) -> int:
    for index, task in enumerate(tasks):
        if task.id == task_id:
            return index
    label = _task_label(tasks, task_id)
    raise ValueError(
        f'Не нашёл задачу "{label}". Проверьте название или выберите задачу из списка.'
    )


def _validate_predecessors(tasks: list[Task], predecessor_ids: list[str]) -> None:
    task_ids = {task.id for task in tasks}
    for predecessor_id in predecessor_ids:
        if predecessor_id not in task_ids:
            label = _task_label(tasks, predecessor_id)
            raise ValueError(
                f'Не нашёл задачу-предшественника "{label}". '
                "Проверьте название или выберите задачу из списка."
            )


def recalculate_plan(
    tasks: list[Task],
    project_start_date: date | None = None,
) -> list[Task]:
    anchor = project_start_date or _infer_project_start_date(tasks) or date.today()
    return recalculate_schedule(tasks, anchor)


def _recalculate_after_change(tasks: list[Task], updated: list[Task]) -> list[Task]:
    anchor = _infer_project_start_date(tasks) or date.today()
    return recalculate_schedule(updated, anchor)


def validate_plan(tasks: list[Task]) -> None:
    recalculate_plan(tasks)


def add_task(tasks: list[Task], payload: AddTaskPayload | dict) -> list[Task]:
    data = AddTaskPayload.model_validate(payload)
    updated = get_current_plan(tasks)
    _validate_predecessors(updated, data.predecessors)
    updated.append(
        Task(
            id=_next_task_id(updated),
            name=data.name,
            description=data.description,
            assignee=data.assignee,
            duration=data.duration,
            predecessors=list(data.predecessors),
        )
    )
    return _recalculate_after_change(tasks, updated)


def update_task(tasks: list[Task], payload: UpdateTaskPayload | dict) -> list[Task]:
    data = UpdateTaskPayload.model_validate(payload)
    updated = get_current_plan(tasks)
    index = _find_task_index(updated, data.task_id)
    task = updated[index]
    updates: dict[str, object] = {}
    if data.name is not None:
        updates["name"] = data.name
    if data.description is not None:
        updates["description"] = data.description
    if data.assignee is not None:
        updates["assignee"] = data.assignee
    if data.duration is not None:
        updates["duration"] = data.duration
    if data.predecessors is not None:
        _validate_predecessors(updated, data.predecessors)
        updates["predecessors"] = list(data.predecessors)
    updated[index] = task.model_copy(update=updates)
    return _recalculate_after_change(tasks, updated)


def delete_task(tasks: list[Task], payload: DeleteTaskPayload | dict) -> list[Task]:
    data = DeleteTaskPayload.model_validate(payload)
    index = _find_task_index(tasks, data.task_id)
    task_to_delete = tasks[index]
    dependents = [task for task in tasks if data.task_id in task.predecessors]
    if dependents:
        dependent_names = ", ".join(task.name for task in dependents)
        raise ValueError(
            f'Нельзя удалить задачу "{task_to_delete.name}", '
            f"потому что от неё зависят другие задачи: {dependent_names}."
        )

    updated = [task for task in tasks if task.id != data.task_id]
    return _recalculate_after_change(tasks, updated)


def move_task(tasks: list[Task], payload: MoveTaskPayload | dict) -> list[Task]:
    data = MoveTaskPayload.model_validate(payload)
    updated = get_current_plan(tasks)
    index = _find_task_index(updated, data.task_id)
    task = updated[index]
    updated[index] = task.model_copy(
        update={"start_offset_days": task.start_offset_days + data.offset_days}
    )
    return _recalculate_after_change(tasks, updated)


def change_assignee(tasks: list[Task], payload: ChangeAssigneePayload | dict) -> list[Task]:
    data = ChangeAssigneePayload.model_validate(payload)
    updated = get_current_plan(tasks)
    index = _find_task_index(updated, data.task_id)
    task = updated[index]
    updated[index] = task.model_copy(update={"assignee": data.assignee})
    return _recalculate_after_change(tasks, updated)


def change_duration(tasks: list[Task], payload: ChangeDurationPayload | dict) -> list[Task]:
    data = ChangeDurationPayload.model_validate(payload)
    updated = get_current_plan(tasks)
    index = _find_task_index(updated, data.task_id)
    task = updated[index]
    updated[index] = task.model_copy(update={"duration": data.duration})
    return _recalculate_after_change(tasks, updated)


def add_dependency(tasks: list[Task], payload: DependencyPayload | dict) -> list[Task]:
    data = DependencyPayload.model_validate(payload)
    updated = get_current_plan(tasks)
    index = _find_task_index(updated, data.task_id)
    _validate_predecessors(updated, [data.predecessor_id])
    task = updated[index]
    if data.predecessor_id not in task.predecessors:
        updated[index] = task.model_copy(
            update={"predecessors": [*task.predecessors, data.predecessor_id]}
        )
    return _recalculate_after_change(tasks, updated)


def remove_dependency(tasks: list[Task], payload: DependencyPayload | dict) -> list[Task]:
    data = DependencyPayload.model_validate(payload)
    updated = get_current_plan(tasks)
    index = _find_task_index(updated, data.task_id)
    task = updated[index]
    if data.predecessor_id not in task.predecessors:
        label = _task_label(updated, data.predecessor_id)
        raise ValueError(
            f'Не нашёл задачу-предшественника "{label}". '
            "Проверьте название или выберите задачу из списка."
        )
    updated[index] = task.model_copy(
        update={
            "predecessors": [
                predecessor_id
                for predecessor_id in task.predecessors
                if predecessor_id != data.predecessor_id
            ]
        }
    )
    return _recalculate_after_change(tasks, updated)


def apply_agent_command(tasks: list[Task], command: AgentCommand) -> list[Task]:
    validate_agent_payload(command.action, command.payload)

    if command.action == "noop":
        return get_current_plan(tasks)
    if command.action == "add_task":
        return add_task(tasks, command.payload)
    if command.action == "update_task":
        return update_task(tasks, command.payload)
    if command.action == "delete_task":
        return delete_task(tasks, command.payload)
    if command.action == "move_task":
        return move_task(tasks, command.payload)
    if command.action == "change_assignee":
        return change_assignee(tasks, command.payload)
    if command.action == "change_duration":
        return change_duration(tasks, command.payload)
    if command.action == "add_dependency":
        return add_dependency(tasks, command.payload)
    if command.action == "remove_dependency":
        return remove_dependency(tasks, command.payload)

    raise ValueError(f"ИИ вернул неизвестное действие: {command.action}.")
