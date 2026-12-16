import httpx
from typing import Optional
from app.config import Settings


class ProviderError(Exception):
    def __init__(self, message: str, status_code: int = 502):
        self.message = message
        self.status_code = status_code
        super().__init__(message)


class ChatProvider:
    def __init__(self, settings: Settings, client: Optional[httpx.AsyncClient] = None):
        self.settings = settings
        self.client = client

    async def complete(self, messages: list[dict], max_tokens: int) -> str:
        if not self.settings.provider_api_key:
            raise ProviderError("The model provider API key is not configured.", 503)
        try:
            if self.client is not None:
                response = await self.client.post(
                    f"{self.settings.provider_base_url.rstrip('/')}/chat/completions",
                    headers={"Authorization": f"Bearer {self.settings.provider_api_key}"},
                    json={"model": self.settings.model_name, "messages": messages,
                          "max_tokens": min(max_tokens, self.settings.max_output_tokens), "temperature": 0.2},
                )
            else:
                async with httpx.AsyncClient(timeout=self.settings.request_timeout_seconds) as client:
                    response = await client.post(
                        f"{self.settings.provider_base_url.rstrip('/')}/chat/completions",
                        headers={"Authorization": f"Bearer {self.settings.provider_api_key}"},
                        json={"model": self.settings.model_name, "messages": messages,
                              "max_tokens": min(max_tokens, self.settings.max_output_tokens), "temperature": 0.2},
                    )
            if response.status_code == 429:
                raise ProviderError("The model provider rate limit was reached.", 429)
            response.raise_for_status()
            content = response.json()["choices"][0]["message"]["content"]
            if not isinstance(content, str) or not content.strip():
                raise ValueError("empty model response")
            return content.strip()
        except ProviderError:
            raise
        except httpx.TimeoutException as exc:
            raise ProviderError("The model provider request timed out.", 504) from exc
        except httpx.HTTPStatusError as exc:
            raise ProviderError("The model provider returned an error.", 502) from exc
        except (httpx.RequestError, KeyError, IndexError, TypeError, ValueError) as exc:
            raise ProviderError("The model provider could not complete the request.", 502) from exc
