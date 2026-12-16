import httpx
import pytest
from app.config import Settings
from app.provider import ChatProvider, ProviderError


@pytest.mark.asyncio
async def test_chat_provider_sends_mocked_completion_request():
    seen = []
    async def handler(request):
        seen.append(request)
        return httpx.Response(200, json={"choices": [{"message": {"content": " Suggested code "}}]})
    client = httpx.AsyncClient(transport=httpx.MockTransport(handler), base_url="https://model.test")
    config = Settings(database_url="postgresql://unused", session_secret="a" * 32,
                      token_encryption_key="eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHg",
                      provider_api_key="secret", provider_base_url="https://model.test/v1")
    assert await ChatProvider(config, client).complete([{"role": "user", "content": "hi"}], 200) == "Suggested code"
    assert seen[0].url.path == "/v1/chat/completions"
    assert seen[0].headers["authorization"] == "Bearer secret"
    await client.aclose()


@pytest.mark.asyncio
async def test_chat_provider_reports_missing_key():
    config = Settings(database_url="postgresql://unused", session_secret="a" * 32,
                      token_encryption_key="eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHg")
    with pytest.raises(ProviderError) as error:
        await ChatProvider(config).complete([], 200)
    assert error.value.status_code == 503
