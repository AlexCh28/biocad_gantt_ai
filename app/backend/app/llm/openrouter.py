import httpx

from app.core.config import Settings


class OpenRouterNotConfiguredError(RuntimeError):
    pass


class OpenRouterAPIError(RuntimeError):
    pass


class OpenRouterClient:
    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._client = httpx.AsyncClient(
            base_url=settings.openrouter_base_url,
            timeout=60.0,
        )

    async def create_chat_completion(
        self,
        messages: list[dict[str, str]],
        response_format: dict | None = None,
    ) -> str:
        if not self._settings.openrouter_api_key:
            raise OpenRouterNotConfiguredError("OpenRouter API key is not configured")

        headers: dict[str, str] = {
            "Authorization": f"Bearer {self._settings.openrouter_api_key}",
            "Content-Type": "application/json",
        }
        if self._settings.openrouter_site_url:
            headers["HTTP-Referer"] = self._settings.openrouter_site_url
        if self._settings.openrouter_app_name:
            headers["X-Title"] = self._settings.openrouter_app_name

        body: dict[str, object] = {
            "model": self._settings.resolved_openrouter_model,
            "messages": messages,
            "temperature": 0,
        }
        if response_format is not None:
            body["response_format"] = response_format

        try:
            response = await self._client.post(
                "/chat/completions",
                headers=headers,
                json=body,
            )
        except httpx.HTTPError as error:
            raise OpenRouterAPIError("OpenRouter service is unavailable") from error

        if response.status_code >= 400:
            detail = "OpenRouter request failed"
            try:
                payload = response.json()
                error_message = payload.get("error", {})
                if isinstance(error_message, dict) and error_message.get("message"):
                    detail = f"OpenRouter request failed: {error_message['message']}"
            except ValueError:
                pass
            raise OpenRouterAPIError(detail)

        try:
            payload = response.json()
            return payload["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError) as error:
            raise OpenRouterAPIError("OpenRouter returned an unexpected response") from error

    async def close(self) -> None:
        await self._client.aclose()
