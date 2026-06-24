from io import BytesIO

import pandas as pd

from app.schemas.plan import Task

REQUIRED_IMPORT_COLUMNS = [
    "задача",
    "описание",
    "исполнитель",
    "длительность",
    "предшественники",
]

EXPORT_COLUMNS = [
    "задача",
    "описание",
    "исполнитель",
    "длительность",
    "предшественники",
    "дата начала",
    "дата окончания",
]


def _normalize_column_name(column: object) -> str:
    return str(column).strip().lower()


def _parse_predecessor_names(value: object) -> list[str]:
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return []
    text = str(value).strip()
    if not text:
        return []
    return [part.strip() for part in text.split(",") if part.strip()]


def _is_cell_empty(value: object) -> bool:
    if value is None:
        return True
    if isinstance(value, float) and pd.isna(value):
        return True
    return not str(value).strip()


def _is_row_fully_empty(row: pd.Series, column_map: dict[str, object]) -> bool:
    return all(_is_cell_empty(row[column_map[column]]) for column in REQUIRED_IMPORT_COLUMNS)


def import_tasks_from_excel(file_bytes: bytes) -> list[Task]:
    try:
        dataframe = pd.read_excel(BytesIO(file_bytes), engine="openpyxl")
    except Exception as error:
        raise ValueError(
            "Не удалось прочитать файл Excel. Убедитесь, что это корректный .xlsx."
        ) from error

    if dataframe.empty:
        raise ValueError("В файле Excel нет строк с задачами")

    column_map = {_normalize_column_name(column): column for column in dataframe.columns}
    missing_columns = [
        column for column in REQUIRED_IMPORT_COLUMNS if column not in column_map
    ]
    if missing_columns:
        raise ValueError(
            f"Отсутствуют обязательные столбцы: {', '.join(missing_columns)}"
        )

    raw_tasks: list[dict[str, object]] = []
    seen_names: set[str] = set()

    for row_index, row in dataframe.iterrows():
        if _is_row_fully_empty(row, column_map):
            continue

        name_value = row[column_map["задача"]]
        if _is_cell_empty(name_value):
            raise ValueError(f"Строка {row_index + 2}: название задачи не может быть пустым")
        name = str(name_value).strip()
        if name in seen_names:
            raise ValueError(
                f'В Excel найдено повторяющееся название задачи: "{name}". '
                "Названия задач должны быть уникальными."
            )
        seen_names.add(name)

        duration_value = row[column_map["длительность"]]
        if duration_value is None or (
            isinstance(duration_value, float) and pd.isna(duration_value)
        ):
            raise ValueError(f"Строка {row_index + 2}: длительность должна быть положительным числом")
        try:
            duration = int(duration_value)
        except (TypeError, ValueError) as error:
            raise ValueError(
                f"Строка {row_index + 2}: длительность должна быть положительным числом"
            ) from error
        if duration <= 0:
            raise ValueError(f"Строка {row_index + 2}: длительность должна быть положительным числом")
        if isinstance(duration_value, (int, float)) and float(duration_value) != duration:
            raise ValueError(f"Строка {row_index + 2}: длительность должна быть положительным числом")

        description_value = row[column_map["описание"]]
        description = None
        if description_value is not None and not (
            isinstance(description_value, float) and pd.isna(description_value)
        ):
            description = str(description_value).strip() or None

        assignee_value = row[column_map["исполнитель"]]
        assignee = None
        if assignee_value is not None and not (
            isinstance(assignee_value, float) and pd.isna(assignee_value)
        ):
            assignee = str(assignee_value).strip() or None

        predecessor_names = _parse_predecessor_names(
            row[column_map["предшественники"]]
        )

        raw_tasks.append(
            {
                "name": name,
                "description": description,
                "assignee": assignee,
                "duration": duration,
                "predecessor_names": predecessor_names,
            }
        )

    if not raw_tasks:
        raise ValueError("В файле Excel нет строк с задачами")

    name_to_id = {task["name"]: f"task-{index}" for index, task in enumerate(raw_tasks, start=1)}

    tasks: list[Task] = []
    for index, raw_task in enumerate(raw_tasks, start=1):
        predecessors: list[str] = []
        for predecessor_name in raw_task["predecessor_names"]:
            if predecessor_name not in name_to_id:
                raise ValueError(
                    f"Строка {index + 1}: неизвестная задача-предшественник: {predecessor_name}"
                )
            predecessors.append(name_to_id[predecessor_name])

        tasks.append(
            Task(
                id=f"task-{index}",
                name=str(raw_task["name"]),
                description=raw_task["description"],
                assignee=raw_task["assignee"],
                duration=int(raw_task["duration"]),
                predecessors=predecessors,
            )
        )

    return tasks


def export_tasks_to_excel(tasks: list[Task]) -> bytes:
    id_to_name = {task.id: task.name for task in tasks}
    rows = []

    for task in tasks:
        predecessor_names = [
            id_to_name[predecessor_id]
            for predecessor_id in task.predecessors
            if predecessor_id in id_to_name
        ]
        rows.append(
            {
                "задача": task.name,
                "описание": task.description or "",
                "исполнитель": task.assignee or "",
                "длительность": task.duration,
                "предшественники": ", ".join(predecessor_names),
                "дата начала": task.start_date.isoformat() if task.start_date else "",
                "дата окончания": task.end_date.isoformat() if task.end_date else "",
            }
        )

    dataframe = pd.DataFrame(rows, columns=EXPORT_COLUMNS)
    buffer = BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        dataframe.to_excel(writer, index=False, sheet_name="План")
    return buffer.getvalue()
