import pytest
import pytest_socket

from app.core.config import Settings
from app.llm.openrouter import OpenRouterClient


@pytest.mark.filterwarnings(
    "ignore:A test tried to use socket.getaddrinfo:UserWarning:pytest_socket"
)
@pytest.mark.asyncio
async def test_real_openrouter_http_is_blocked() -> None:
    settings = Settings(
        database_url="postgresql+asyncpg://test:test@localhost:5432/test",
        openrouter_api_key="test-fake-key-not-real",
        openrouter_base_url="https://openrouter.ai/api/v1",
    )
    client = OpenRouterClient(settings)

    with pytest.raises((pytest_socket.SocketBlockedError, ExceptionGroup)):
        await client.create_chat_completion(messages=[{"role": "user", "content": "hi"}])

    await client.close()
