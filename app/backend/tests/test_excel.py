from datetime import date
from io import BytesIO

import pandas as pd
import pytest

from app.services.excel import (
    EXPORT_COLUMNS,
    _parse_predecessor_names,
    import_tasks_from_excel,
    export_tasks_to_excel,
)
from app.services.schedule import recalculate_schedule
from tests.conftest import build_xlsx, make_task


def test_import_tasks_from_sample_plan_xlsx(sample_plan_xlsx: bytes) -> None:
    tasks = import_tasks_from_excel(sample_plan_xlsx)

    assert len(tasks) >= 1
    assert tasks[0].id == "task-1"
    assert all(task.id.startswith("task-") for task in tasks)


def test_import_tasks_from_excel_empty_sheet() -> None:
    file_bytes = build_xlsx([])

    with pytest.raises(ValueError, match="В файле Excel нет строк с задачами"):
        import_tasks_from_excel(file_bytes)


def test_import_tasks_from_excel_missing_column() -> None:
    file_bytes = build_xlsx(
        [{"задача": "Тест", "длительность": 1}],
        columns=["задача", "длительность"],
    )

    with pytest.raises(ValueError, match="Отсутствуют обязательные столбцы"):
        import_tasks_from_excel(file_bytes)


def test_import_tasks_from_excel_empty_task_name() -> None:
    file_bytes = build_xlsx(
        [
            {
                "задача": "",
                "описание": "",
                "исполнитель": "",
                "длительность": 1,
                "предшественники": "",
            }
        ]
    )

    with pytest.raises(ValueError, match="название задачи не может быть пустым"):
        import_tasks_from_excel(file_bytes)


@pytest.mark.parametrize(
    "duration",
    [0, "abc"],
)
def test_import_tasks_from_excel_invalid_duration(duration: object) -> None:
    file_bytes = build_xlsx(
        [
            {
                "задача": "Задача",
                "описание": "",
                "исполнитель": "",
                "длительность": duration,
                "предшественники": "",
            }
        ]
    )

    with pytest.raises(ValueError, match="длительность должна быть положительным числом"):
        import_tasks_from_excel(file_bytes)


def test_import_tasks_from_excel_unknown_predecessor() -> None:
    file_bytes = build_xlsx(
        [
            {
                "задача": "Задача",
                "описание": "",
                "исполнитель": "",
                "длительность": 1,
                "предшественники": "Несуществующая",
            }
        ]
    )

    with pytest.raises(ValueError, match="неизвестная задача-предшественник"):
        import_tasks_from_excel(file_bytes)


def test_import_tasks_from_excel_case_insensitive_headers() -> None:
    file_bytes = build_xlsx(
        [
            {
                "ЗАДАЧА": "Задача",
                "Описание": "",
                "Исполнитель": "",
                "Длительность": 2,
                "Предшественники": "",
            }
        ],
        columns=["ЗАДАЧА", "Описание", "Исполнитель", "Длительность", "Предшественники"],
    )

    tasks = import_tasks_from_excel(file_bytes)

    assert len(tasks) == 1
    assert tasks[0].name == "Задача"
    assert tasks[0].duration == 2


def test_import_tasks_from_excel_multiple_predecessors() -> None:
    file_bytes = build_xlsx(
        [
            {
                "задача": "A",
                "описание": "",
                "исполнитель": "",
                "длительность": 1,
                "предшественники": "",
            },
            {
                "задача": "B",
                "описание": "",
                "исполнитель": "",
                "длительность": 1,
                "предшественники": "",
            },
            {
                "задача": "C",
                "описание": "",
                "исполнитель": "",
                "длительность": 1,
                "предшественники": "A, B",
            },
        ]
    )

    tasks = import_tasks_from_excel(file_bytes)
    task_by_name = {task.name: task for task in tasks}

    assert task_by_name["C"].predecessors == ["task-1", "task-2"]


def test_export_tasks_to_excel_returns_bytes(project_start: date) -> None:
    tasks = recalculate_schedule(
        [
            make_task("task-1", "Задача", 2),
            make_task("task-2", "Зависимая", 1, predecessors=["task-1"]),
        ],
        project_start,
    )

    file_bytes = export_tasks_to_excel(tasks)

    assert file_bytes
    dataframe = pd.read_excel(BytesIO(file_bytes), engine="openpyxl")
    assert list(dataframe.columns) == EXPORT_COLUMNS


def test_export_tasks_to_excel_dates_are_iso(project_start: date) -> None:
    tasks = recalculate_schedule([make_task("task-1", "Задача", 2)], project_start)

    file_bytes = export_tasks_to_excel(tasks)
    dataframe = pd.read_excel(BytesIO(file_bytes), engine="openpyxl")

    assert dataframe.loc[0, "дата начала"] == project_start.isoformat()
    assert dataframe.loc[0, "дата окончания"] == tasks[0].end_date.isoformat()


def test_export_import_round_trip(project_start: date) -> None:
    original = recalculate_schedule(
        [
            make_task("task-1", "Анализ", 2),
            make_task("task-2", "Разработка", 3, predecessors=["task-1"]),
        ],
        project_start,
    )

    imported = import_tasks_from_excel(export_tasks_to_excel(original))

    assert [task.name for task in imported] == [task.name for task in original]
    assert [task.duration for task in imported] == [task.duration for task in original]
    assert [task.predecessors for task in imported] == [
        task.predecessors for task in original
    ]


def test_parse_predecessor_names_empty_and_whitespace() -> None:
    assert _parse_predecessor_names(None) == []
    assert _parse_predecessor_names("") == []
    assert _parse_predecessor_names("   ") == []


def test_import_tasks_from_excel_nan_task_name() -> None:
    import math

    file_bytes = build_xlsx(
        [
            {
                "задача": math.nan,
                "описание": "",
                "исполнитель": "",
                "длительность": 1,
                "предшественники": "",
            }
        ]
    )

    with pytest.raises(ValueError, match="название задачи не может быть пустым"):
        import_tasks_from_excel(file_bytes)


def test_import_tasks_from_excel_duplicate_task_name() -> None:
    file_bytes = build_xlsx(
        [
            {
                "задача": "Backend API",
                "описание": "",
                "исполнитель": "",
                "длительность": 1,
                "предшественники": "",
            },
            {
                "задача": "Backend API",
                "описание": "",
                "исполнитель": "",
                "длительность": 2,
                "предшественники": "",
            },
        ]
    )

    with pytest.raises(ValueError, match="повторяющееся название задачи"):
        import_tasks_from_excel(file_bytes)


def test_import_tasks_from_excel_skips_fully_empty_row() -> None:
    file_bytes = build_xlsx(
        [
            {
                "задача": "Задача A",
                "описание": "",
                "исполнитель": "",
                "длительность": 1,
                "предшественники": "",
            },
            {
                "задача": "",
                "описание": "",
                "исполнитель": "",
                "длительность": "",
                "предшественники": "",
            },
            {
                "задача": "Задача B",
                "описание": "",
                "исполнитель": "",
                "длительность": 2,
                "предшественники": "",
            },
        ]
    )

    tasks = import_tasks_from_excel(file_bytes)

    assert len(tasks) == 2
    assert [task.name for task in tasks] == ["Задача A", "Задача B"]


def test_import_tasks_from_excel_rejects_float_duration() -> None:
    file_bytes = build_xlsx(
        [
            {
                "задача": "Задача",
                "описание": "",
                "исполнитель": "",
                "длительность": 2.7,
                "предшественники": "",
            }
        ]
    )

    with pytest.raises(ValueError, match="длительность должна быть положительным числом"):
        import_tasks_from_excel(file_bytes)


def test_import_tasks_from_excel_partially_filled_row() -> None:
    file_bytes = build_xlsx(
        [
            {
                "задача": "",
                "описание": "",
                "исполнитель": "",
                "длительность": 3,
                "предшественники": "",
            }
        ]
    )

    with pytest.raises(ValueError, match="название задачи не может быть пустым"):
        import_tasks_from_excel(file_bytes)


def test_import_tasks_from_excel_corrupt_file() -> None:
    with pytest.raises(ValueError, match="Не удалось прочитать файл Excel"):
        import_tasks_from_excel(b"not an excel file")
