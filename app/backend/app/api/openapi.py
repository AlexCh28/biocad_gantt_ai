from pydantic import BaseModel

XLSX_MEDIA_TYPE = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"


class ErrorResponse(BaseModel):
    detail: str


def _error_response(status: int, description: str) -> dict[int, dict]:
    return {status: {"model": ErrorResponse, "description": description}}


PLAN_BAD_REQUEST = _error_response(400, "Ошибка валидации плана или входных данных")
CHAT_BAD_REQUEST = _error_response(400, "Ошибка обработки команды или состояния плана")
CHAT_NOT_CONFIGURED = _error_response(500, "OpenRouter API key не настроен")
CHAT_UPSTREAM_ERROR = _error_response(502, "Ошибка при обращении к LLM-провайдеру")

PLAN_READ_RESPONSES = {**PLAN_BAD_REQUEST}
PLAN_WRITE_RESPONSES = {**PLAN_BAD_REQUEST}
CHAT_RESPONSES = {
    **CHAT_BAD_REQUEST,
    **CHAT_NOT_CONFIGURED,
    **CHAT_UPSTREAM_ERROR,
}

EXPORT_EXCEL_RESPONSES = {
    200: {
        "description": "Файл Excel с планом (.xlsx)",
        "content": {
            XLSX_MEDIA_TYPE: {
                "schema": {"type": "string", "format": "binary"},
            },
        },
    },
    **PLAN_BAD_REQUEST,
}
