import json
from types import SimpleNamespace

import pytest

from app.schemas.plan import Task
from app.services.agent import (
    build_user_message,
    extract_json_object,
    handle_chat_message,
)
from tests.conftest import make_task


def test_extract_json_object_plain() -> None:
    payload = extract_json_object('{"action": "noop", "payload": {}, "assistant_message": "ok"}')
    assert payload["action"] == "noop"


def test_extract_json_object_markdown_fence() -> None:
    text = """```json
{"action": "noop", "payload": {}, "assistant_message": "ok"}
```"""
    payload = extract_json_object(text)
    assert payload["action"] == "noop"


def test_extract_json_object_invalid_json() -> None:
    with pytest.raises(ValueError, match="Не удалось разобрать ответ ИИ"):
        extract_json_object("not json")


def test_extract_json_object_non_object() -> None:
    with pytest.raises(ValueError, match="Не удалось разобрать ответ ИИ"):
        extract_json_object("[1, 2, 3]")


def test_build_user_message_contains_task_summary() -> None:
    tasks = [make_task("task-1", "Задача A", 2)]
    message = build_user_message("Добавь задачу", tasks)

    assert "Добавь задачу" in message
    assert "task-1 → Задача A" in message
    assert '"id": "task-1"' in message


@pytest.mark.asyncio
async def test_handle_chat_message_applies_command(monkeypatch: pytest.MonkeyPatch) -> None:
    tasks = [make_task("task-1", "Задача", 1)]

    async def fake_completion(messages, response_format=None):
        return json.dumps(
            {
                "action": "change_assignee",
                "payload": {"task_id": "task-1", "assignee": "Иван"},
                "assistant_message": "Готово.",
            },
            ensure_ascii=False,
        )

    monkeypatch.setattr(
        "app.services.agent._get_client",
        lambda: SimpleNamespace(create_chat_completion=fake_completion),
    )

    response = await handle_chat_message("Поменяй исполнителя на Ивана", tasks)

    assert response.assistant_message == "Готово."
    assert response.tasks[0].assignee == "Иван"


@pytest.mark.asyncio
async def test_handle_chat_message_invalid_llm_json(monkeypatch: pytest.MonkeyPatch) -> None:
    tasks = [make_task("task-1", "Задача", 1)]

    async def fake_completion(messages, response_format=None):
        return "not json"

    monkeypatch.setattr(
        "app.services.agent._get_client",
        lambda: SimpleNamespace(create_chat_completion=fake_completion),
    )

    with pytest.raises(ValueError, match="Не удалось разобрать ответ ИИ"):
        await handle_chat_message("test", tasks)


@pytest.mark.asyncio
async def test_handle_chat_message_invalid_agent_command(monkeypatch: pytest.MonkeyPatch) -> None:
    tasks = [make_task("task-1", "Задача", 1)]

    async def fake_completion(messages, response_format=None):
        return json.dumps(
            {
                "action": "change_duration",
                "payload": {"task_id": "task-1", "duration": 0},
                "assistant_message": "Готово.",
            },
            ensure_ascii=False,
        )

    monkeypatch.setattr(
        "app.services.agent._get_client",
        lambda: SimpleNamespace(create_chat_completion=fake_completion),
    )

    with pytest.raises(ValueError):
        await handle_chat_message("test", tasks)


@pytest.mark.asyncio
async def test_handle_chat_message_task_not_found(monkeypatch: pytest.MonkeyPatch) -> None:
    tasks = [make_task("task-1", "Задача", 1)]

    async def fake_completion(messages, response_format=None):
        return json.dumps(
            {
                "action": "delete_task",
                "payload": {"task_id": "task-99"},
                "assistant_message": "Удалено.",
            },
            ensure_ascii=False,
        )

    monkeypatch.setattr(
        "app.services.agent._get_client",
        lambda: SimpleNamespace(create_chat_completion=fake_completion),
    )

    with pytest.raises(ValueError, match="Не нашёл задачу"):
        await handle_chat_message("Удали задачу", tasks)
