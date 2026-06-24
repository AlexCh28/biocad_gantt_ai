import json
import re

from pydantic import ValidationError

from app.core.config import settings
from app.llm.openrouter import OpenRouterClient
from app.mcp_server.tools import apply_agent_command
from app.schemas.agent import AgentCommand, validate_agent_payload
from app.schemas.plan import ChatResponse, Task

_client: OpenRouterClient | None = None

SYSTEM_PROMPT = """Ты AI-агент для редактирования плана задач диаграммы Гантта.

Тебе передают текущий план задач и команду пользователя.
Твоя задача — вернуть строго один JSON-объект без markdown.

Доступные действия:
add_task, update_task, move_task, change_assignee, change_duration, add_dependency, remove_dependency, delete_task, noop.

Используй только task id из текущего плана.
Если пользователь называет задачу по имени, найди соответствующий task id в списке задач.
Если задача не найдена или команда неоднозначна, верни action="noop" и объясни проблему в assistant_message.
Не придумывай несуществующие task id.
duration всегда положительное целое число.
predecessors всегда список task id.
assistant_message должен быть на русском языке.

Формат ответа:
{
  "action": "...",
  "payload": {...},
  "assistant_message": "..."
}

Примеры payload:
- add_task: {"name": "...", "description": "...", "duration": 3, "assignee": "...", "predecessors": ["task-2"]}
- update_task: {"task_id": "task-3", "name": "...", "description": "...", "assignee": "...", "duration": 5, "predecessors": ["task-1"]}
- move_task: {"task_id": "task-3", "offset_days": 2}
- change_assignee: {"task_id": "task-3", "assignee": "Иван"}
- change_duration: {"task_id": "task-3", "duration": 5}
- add_dependency: {"task_id": "task-4", "predecessor_id": "task-3"}
- remove_dependency: {"task_id": "task-4", "predecessor_id": "task-3"}
- delete_task: {"task_id": "task-4"}
- noop: {}
"""

INVALID_JSON_MESSAGE = "Не удалось разобрать ответ ИИ. Попробуйте переформулировать команду."
INVALID_COMMAND_MESSAGE = "Некорректная команда от ИИ."


def _get_client() -> OpenRouterClient:
    global _client
    if _client is None:
        _client = OpenRouterClient(settings)
    return _client


def extract_json_object(text: str) -> dict:
    stripped = text.strip()
    fence_match = re.search(r"```(?:json)?\s*([\s\S]*?)\s*```", stripped)
    if fence_match:
        stripped = fence_match.group(1).strip()

    try:
        payload = json.loads(stripped)
    except json.JSONDecodeError as error:
        raise ValueError(INVALID_JSON_MESSAGE) from error

    if not isinstance(payload, dict):
        raise ValueError(INVALID_JSON_MESSAGE)
    return payload


def _parse_agent_command(raw_command: dict) -> AgentCommand:
    try:
        return AgentCommand.model_validate(raw_command)
    except ValidationError as error:
        first_error = error.errors()[0] if error.errors() else None
        if first_error:
            message = first_error.get("msg", INVALID_COMMAND_MESSAGE)
            raise ValueError(str(message)) from error
        raise ValueError(INVALID_COMMAND_MESSAGE) from error


def build_user_message(message: str, tasks: list[Task]) -> str:
    task_summaries = "\n".join(f"{task.id} → {task.name}" for task in tasks)
    tasks_json = json.dumps(
        [task.model_dump(mode="json") for task in tasks],
        ensure_ascii=False,
        indent=2,
    )
    return (
        f"Команда пользователя:\n{message}\n\n"
        f"Список задач (id → name):\n{task_summaries}\n\n"
        f"Текущие задачи (JSON):\n{tasks_json}"
    )


async def handle_chat_message(message: str, tasks: list[Task]) -> ChatResponse:
    client = _get_client()
    response_text = await client.create_chat_completion(
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": build_user_message(message, tasks)},
        ],
        response_format={"type": "json_object"},
    )

    raw_command = extract_json_object(response_text)
    command = _parse_agent_command(raw_command)
    validate_agent_payload(command.action, command.payload)

    updated_tasks = apply_agent_command(tasks, command)
    return ChatResponse(assistant_message=command.assistant_message, tasks=updated_tasks)
