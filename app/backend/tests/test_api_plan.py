from io import BytesIO

import pandas as pd
import pytest
from fastapi.testclient import TestClient

from app.api.routes.plan import CHAT_STUB_MESSAGE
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


def test_chat_stub(client: TestClient) -> None:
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

    assert response.status_code == 200
    payload = response.json()
    assert payload["assistant_message"] == CHAT_STUB_MESSAGE
    assert len(payload["tasks"]) == len(tasks)
    assert payload["tasks"][0]["id"] == tasks[0]["id"]
    assert payload["tasks"][0]["name"] == tasks[0]["name"]
    assert payload["tasks"][0]["duration"] == tasks[0]["duration"]
