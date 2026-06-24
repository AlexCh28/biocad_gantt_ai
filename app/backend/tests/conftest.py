import os
from datetime import date
from io import BytesIO
from pathlib import Path

import pandas as pd
import pytest
from fastapi.testclient import TestClient

os.environ.setdefault(
    "DATABASE_URL",
    "postgresql+asyncpg://test:test@localhost:5432/test",
)
os.environ.setdefault("OPENROUTER_API_KEY", "test-fake-key-not-real")
os.environ.setdefault("OPENROUTER_MODEL", "test/model")

from app.main import app
from app.schemas.plan import Task
from app.services.excel import REQUIRED_IMPORT_COLUMNS

REPO_ROOT = Path(__file__).resolve().parents[3]
SAMPLE_PLAN_XLSX_PATH = REPO_ROOT / "examples" / "sample_plan.xlsx"


def pytest_addoption(parser: pytest.Parser) -> None:
    parser.addoption(
        "--run-llm",
        action="store_true",
        default=False,
        help="Run LLM integration tests that may call real OpenRouter API",
    )


def pytest_collection_modifyitems(config: pytest.Config, items: list[pytest.Item]) -> None:
    if config.getoption("--run-llm"):
        return
    skip_marker = pytest.mark.skip(reason="LLM integration tests disabled; use --run-llm")
    for item in items:
        if "llm_integration" in item.keywords:
            item.add_marker(skip_marker)


@pytest.fixture(autouse=True)
def block_network(request: pytest.FixtureRequest) -> None:
    if request.config.getoption("--run-llm") and "llm_integration" in request.keywords:
        return

    import pytest_socket

    pytest_socket.disable_socket(allow_unix_socket=True)


@pytest.fixture(autouse=True)
def reset_agent_client() -> None:
    import app.services.agent as agent_module

    agent_module._client = None


def build_xlsx(rows: list[dict[str, object]], columns: list[str] | None = None) -> bytes:
    dataframe = pd.DataFrame(rows, columns=columns or REQUIRED_IMPORT_COLUMNS)
    buffer = BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        dataframe.to_excel(writer, index=False, sheet_name="План")
    return buffer.getvalue()


def make_task(
    id: str,
    name: str,
    duration: int,
    predecessors: list[str] | None = None,
    start_date: date | None = None,
    end_date: date | None = None,
    start_offset_days: int = 0,
) -> Task:
    return Task(
        id=id,
        name=name,
        duration=duration,
        predecessors=predecessors or [],
        start_date=start_date,
        end_date=end_date,
        start_offset_days=start_offset_days,
    )


@pytest.fixture
def client() -> TestClient:
    return TestClient(app)


@pytest.fixture
def project_start() -> date:
    return date(2026, 1, 6)


@pytest.fixture
def sample_tasks() -> list[Task]:
    return [
        make_task("task-a", "Задача A", 2),
        make_task("task-b", "Задача B", 3, predecessors=["task-a"]),
        make_task("task-c", "Задача C", 1, predecessors=["task-b"]),
    ]


@pytest.fixture
def sample_plan_xlsx() -> bytes:
    return SAMPLE_PLAN_XLSX_PATH.read_bytes()
