import httpx

from app.core.config import Settings


class OpenRouterClient:
    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._client = httpx.AsyncClient(
            base_url=settings.openrouter_base_url,
            timeout=60.0,
        )

    async def chat_completion(self, messages: list[dict]) -> dict:
        if not self._settings.openrouter_api_key:
            raise RuntimeError("OPENROUTER_API_KEY is not configured")

        # TODO: POST /chat/completions with OpenRouter API
        raise NotImplementedError("OpenRouter chat completion is not implemented yet")

    async def close(self) -> None:
        await self._client.aclose()
