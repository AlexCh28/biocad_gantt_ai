from io import BytesIO
from unittest.mock import AsyncMock, patch

import pandas as pd
import pytest
from fastapi.testclient import TestClient

from app.llm.openrouter import OpenRouterAPIError
from app.schemas.plan import ChatResponse, Task
from tests.conftest import build_xlsx


def test_get_seed_plan(client: TestClient) -> None:
    response = client.get("/api/plan/seed")

    assert response.status_code == 200
    payload = response.json()
    tasks = payload["tasks"]

    assert len(tasks) == 6
    assert all(task["start_date"] and task["end_date"] for task in tasks)

    task_by_id = {task["id"]: task for task in tasks}
    assert task_by_id["task-2"]["start_date"] >= task_by_id["task-1"]["end_date"]
    assert task_by_id["task-5"]["start_date"] >= max(
        task_by_id["task-3"]["end_date"],
        task_by_id["task-4"]["end_date"],
    )


def test_recalculate_plan_with_project_start(client: TestClient) -> None:
    project_start = "2026-01-06"
    response = client.post(
        "/api/plan/recalculate",
        json={
            "project_start_date": project_start,
            "tasks": [
                {
                    "id": "task-1",
                    "name": "Задача 1",
                    "duration": 2,
                    "predecessors": [],
                },
                {
                    "id": "task-2",
                    "name": "Задача 2",
                    "duration": 3,
                    "predecessors": ["task-1"],
                },
            ],
        },
    )

    assert response.status_code == 200
    tasks = response.json()["tasks"]
    assert tasks[0]["start_date"] == project_start
    assert tasks[1]["start_date"] == tasks[0]["end_date"]


def test_recalculate_plan_cycle_returns_400(client: TestClient) -> None:
    response = client.post(
        "/api/plan/recalculate",
        json={
            "tasks": [
                {
                    "id": "task-a",
                    "name": "A",
                    "duration": 1,
                    "predecessors": ["task-b"],
                },
                {
                    "id": "task-b",
                    "name": "B",
                    "duration": 1,
                    "predecessors": ["task-a"],
                },
            ]
        },
    )

    assert response.status_code == 400
    assert "циклическая зависимость" in response.json()["detail"]


def test_recalculate_plan_invalid_duration_returns_422(client: TestClient) -> None:
    response = client.post(
        "/api/plan/recalculate",
        json={
            "tasks": [
                {
                    "id": "task-1",
                    "name": "Задача",
                    "duration": 0,
                    "predecessors": [],
                }
            ]
        },
    )

    assert response.status_code == 422


def test_recalculate_plan_duplicate_id_returns_400(client: TestClient) -> None:
    response = client.post(
        "/api/plan/recalculate",
        json={
            "tasks": [
                {
                    "id": "task-1",
                    "name": "Задача A",
                    "duration": 1,
                    "predecessors": [],
                },
                {
                    "id": "task-1",
                    "name": "Задача B",
                    "duration": 2,
                    "predecessors": [],
                },
            ]
        },
    )

    assert response.status_code == 400
    assert "Дублирующийся" in response.json()["detail"]


def test_recalculate_plan_unknown_predecessor_returns_400(client: TestClient) -> None:
    response = client.post(
        "/api/plan/recalculate",
        json={
            "tasks": [
                {
                    "id": "task-1",
                    "name": "Задача",
                    "duration": 1,
                    "predecessors": ["task-99"],
                }
            ]
        },
    )

    assert response.status_code == 400
    assert "неизвестного предшественника" in response.json()["detail"]


def test_import_excel_success(client: TestClient, sample_plan_xlsx: bytes) -> None:
    response = client.post(
        "/api/plan/import-excel",
        files={
            "file": (
                "sample_plan.xlsx",
                sample_plan_xlsx,
                "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            )
        },
    )

    assert response.status_code == 200
    tasks = response.json()["tasks"]
    assert len(tasks) >= 1
    assert all(task["start_date"] and task["end_date"] for task in tasks)


@pytest.mark.parametrize(
    "filename",
    ["plan.csv", "plan"],
)
def test_import_excel_rejects_non_xlsx(client: TestClient, filename: str) -> None:
    response = client.post(
        "/api/plan/import-excel",
        files={"file": (filename, b"data", "application/octet-stream")},
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Поддерживаются только файлы .xlsx"


def test_import_excel_empty_sheet_returns_400(client: TestClient) -> None:
    response = client.post(
        "/api/plan/import-excel",
        files={
            "file": (
                "empty.xlsx",
                build_xlsx([]),
                "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            )
        },
    )

    assert response.status_code == 400
    assert "нет строк с задачами" in response.json()["detail"]


def test_import_excel_duplicate_name_returns_400(client: TestClient) -> None:
    response = client.post(
        "/api/plan/import-excel",
        files={
            "file": (
                "duplicate.xlsx",
                build_xlsx(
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
                ),
                "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            )
        },
    )

    assert response.status_code == 400
    assert "повторяющееся название задачи" in response.json()["detail"]


def test_import_excel_corrupt_file_returns_400(client: TestClient) -> None:
    response = client.post(
        "/api/plan/import-excel",
        files={
            "file": (
                "corrupt.xlsx",
                b"not an excel file",
                "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            )
        },
    )

    assert response.status_code == 400
    assert "Не удалось прочитать файл Excel" in response.json()["detail"]


def test_export_excel_success(client: TestClient) -> None:
    response = client.post(
        "/api/plan/export-excel",
        json={
            "tasks": [
                {
                    "id": "task-1",
                    "name": "Задача",
                    "duration": 2,
                    "predecessors": [],
                    "start_date": "2026-01-06",
                    "end_date": "2026-01-08",
                }
            ]
        },
    )

    assert response.status_code == 200
    assert (
        response.headers["content-type"]
        == "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
    assert 'filename="gantt-plan.xlsx"' in response.headers["content-disposition"]
    assert response.content


def test_export_excel_empty_tasks(client: TestClient) -> None:
    response = client.post("/api/plan/export-excel", json={"tasks": []})

    assert response.status_code == 200
    dataframe = pd.read_excel(BytesIO(response.content), engine="openpyxl")
    assert dataframe.empty


def test_chat_endpoint(client: TestClient) -> None:
    tasks = [
        {
            "id": "task-1",
            "name": "Задача",
            "duration": 1,
            "predecessors": [],
        }
    ]
    updated_tasks = [
        {
            "id": "task-1",
            "name": "Задача",
            "duration": 1,
            "predecessors": [],
            "assignee": "Иван",
            "start_date": "2026-01-06",
            "end_date": "2026-01-07",
            "start_offset_days": 0,
        }
    ]
    mock_response = ChatResponse(
        assistant_message="Готово. Изменил исполнителя.",
        tasks=[Task.model_validate(task) for task in updated_tasks],
    )

    with patch(
        "app.api.routes.plan.handle_chat_message",
        new=AsyncMock(return_value=mock_response),
    ):
        response = client.post(
            "/api/plan/chat",
            json={"message": "Поменяй исполнителя на Ивана", "tasks": tasks},
        )

    assert response.status_code == 200
    payload = response.json()
    assert payload["assistant_message"] == "Готово. Изменил исполнителя."
    assert payload["tasks"][0]["assignee"] == "Иван"


def test_chat_without_openrouter_key_returns_500(client: TestClient, monkeypatch: pytest.MonkeyPatch) -> None:
    from app.core import config

    monkeypatch.setattr(config.settings, "openrouter_api_key", "")

    tasks = [
        {
            "id": "task-1",
            "name": "Задача",
            "duration": 1,
            "predecessors": [],
        }
    ]
    response = client.post(
        "/api/plan/chat",
        json={"message": "Измени план", "tasks": tasks},
    )

    assert response.status_code == 500
    assert response.json()["detail"] == "OpenRouter API key is not configured."


def test_chat_value_error_returns_400(client: TestClient) -> None:
    tasks = [{"id": "task-1", "name": "Задача", "duration": 1, "predecessors": []}]

    with patch(
        "app.api.routes.plan.handle_chat_message",
        new=AsyncMock(side_effect=ValueError("Не удалось разобрать ответ ИИ. Попробуйте переформулировать команду.")),
    ):
        response = client.post(
            "/api/plan/chat",
            json={"message": "test", "tasks": tasks},
        )

    assert response.status_code == 400
    assert "Не удалось разобрать ответ ИИ" in response.json()["detail"]


def test_chat_openrouter_error_returns_502(client: TestClient) -> None:
    tasks = [{"id": "task-1", "name": "Задача", "duration": 1, "predecessors": []}]

    with patch(
        "app.api.routes.plan.handle_chat_message",
        new=AsyncMock(side_effect=OpenRouterAPIError("OpenRouter request failed")),
    ):
        response = client.post(
            "/api/plan/chat",
            json={"message": "test", "tasks": tasks},
        )

    assert response.status_code == 502
    assert response.json()["detail"] == "Ошибка при обращении к LLM-провайдеру."


def test_chat_delete_task_with_dependents_returns_400(client: TestClient) -> None:
    tasks = [
        {"id": "task-1", "name": "Задача 1", "duration": 2, "predecessors": []},
        {
            "id": "task-2",
            "name": "Задача 2",
            "duration": 3,
            "predecessors": ["task-1"],
            "start_date": "2026-01-06",
            "end_date": "2026-01-09",
        },
        {
            "id": "task-3",
            "name": "Задача 3",
            "duration": 1,
            "predecessors": ["task-2"],
            "start_date": "2026-01-09",
            "end_date": "2026-01-10",
        },
    ]

    with patch(
        "app.api.routes.plan.handle_chat_message",
        new=AsyncMock(
            side_effect=ValueError(
                'Нельзя удалить задачу "Задача 2", потому что от неё зависят другие задачи: Задача 3.'
            )
        ),
    ):
        response = client.post(
            "/api/plan/chat",
            json={"message": "Удали задачу 2", "tasks": tasks},
        )

    assert response.status_code == 400
    assert "Нельзя удалить задачу" in response.json()["detail"]
