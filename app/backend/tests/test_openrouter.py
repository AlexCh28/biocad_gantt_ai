import json
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, patch

import httpx
import pytest

from app.core.config import Settings
from app.llm.openrouter import (
    OpenRouterAPIError,
    OpenRouterClient,
    OpenRouterNotConfiguredError,
)


def _make_settings(api_key: str = "test-key") -> Settings:
    return Settings(
        database_url="postgresql+asyncpg://test:test@localhost:5432/test",
        openrouter_api_key=api_key,
        openrouter_base_url="https://openrouter.ai/api/v1",
        openrouter_model="test/model",
        openrouter_app_name="biocad-gantt-ai",
        openrouter_site_url="http://localhost:5173",
    )


@pytest.mark.asyncio
async def test_create_chat_completion_success() -> None:
    settings = _make_settings()
    client = OpenRouterClient(settings)
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "choices": [{"message": {"content": '{"action":"noop"}'}}],
    }

    with patch.object(client._client, "post", new=AsyncMock(return_value=mock_response)) as mock_post:
        result = await client.create_chat_completion(
            messages=[{"role": "user", "content": "hi"}],
            response_format={"type": "json_object"},
        )

    assert result == '{"action":"noop"}'
    mock_post.assert_awaited_once()
    call_kwargs = mock_post.await_args.kwargs
    assert call_kwargs["json"]["model"] == "test/model"
    assert call_kwargs["json"]["temperature"] == 0
    assert call_kwargs["json"]["response_format"] == {"type": "json_object"}
    assert call_kwargs["headers"]["Authorization"] == "Bearer test-key"
    assert call_kwargs["headers"]["HTTP-Referer"] == "http://localhost:5173"
    assert call_kwargs["headers"]["X-Title"] == "biocad-gantt-ai"

    await client.close()


@pytest.mark.asyncio
async def test_create_chat_completion_not_configured() -> None:
    settings = _make_settings(api_key="")
    client = OpenRouterClient(settings)

    with pytest.raises(OpenRouterNotConfiguredError, match="not configured"):
        await client.create_chat_completion(messages=[{"role": "user", "content": "hi"}])

    await client.close()


@pytest.mark.asyncio
async def test_create_chat_completion_http_error_with_message() -> None:
    settings = _make_settings()
    client = OpenRouterClient(settings)
    mock_response = MagicMock()
    mock_response.status_code = 401
    mock_response.json.return_value = {"error": {"message": "Invalid API key"}}

    with patch.object(client._client, "post", new=AsyncMock(return_value=mock_response)):
        with pytest.raises(OpenRouterAPIError, match="Invalid API key"):
            await client.create_chat_completion(messages=[{"role": "user", "content": "hi"}])

    await client.close()


@pytest.mark.asyncio
async def test_create_chat_completion_http_error_invalid_json_body() -> None:
    settings = _make_settings()
    client = OpenRouterClient(settings)
    mock_response = MagicMock()
    mock_response.status_code = 500
    mock_response.json.side_effect = ValueError("invalid json")

    with patch.object(client._client, "post", new=AsyncMock(return_value=mock_response)):
        with pytest.raises(OpenRouterAPIError, match="OpenRouter request failed"):
            await client.create_chat_completion(messages=[{"role": "user", "content": "hi"}])

    await client.close()


@pytest.mark.asyncio
async def test_create_chat_completion_network_error() -> None:
    settings = _make_settings()
    client = OpenRouterClient(settings)

    with patch.object(
        client._client,
        "post",
        new=AsyncMock(side_effect=httpx.ConnectError("connection refused")),
    ):
        with pytest.raises(OpenRouterAPIError, match="unavailable"):
            await client.create_chat_completion(messages=[{"role": "user", "content": "hi"}])

    await client.close()


@pytest.mark.asyncio
async def test_create_chat_completion_malformed_response() -> None:
    settings = _make_settings()
    client = OpenRouterClient(settings)
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {"choices": []}

    with patch.object(client._client, "post", new=AsyncMock(return_value=mock_response)):
        with pytest.raises(OpenRouterAPIError, match="unexpected response"):
            await client.create_chat_completion(messages=[{"role": "user", "content": "hi"}])

    await client.close()


@pytest.mark.asyncio
async def test_close_calls_aclose() -> None:
    settings = _make_settings()
    client = OpenRouterClient(settings)

    with patch.object(client._client, "aclose", new=AsyncMock()) as mock_aclose:
        await client.close()

    mock_aclose.assert_awaited_once()
