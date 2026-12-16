import base64
import httpx
import pytest
from app.github import GitHubClient
from app.security import encrypt_token, decrypt_token, new_state, state_digest

KEY = base64.urlsafe_b64encode(b"x" * 32).decode().rstrip("=")


def test_encrypted_token_round_trip_and_state_entropy():
    cipher = encrypt_token("secret-token", KEY)
    assert b"secret-token" not in cipher
    assert decrypt_token(cipher, KEY) == "secret-token"
    assert state_digest(new_state()) != state_digest(new_state())


@pytest.mark.asyncio
async def test_repository_list_uses_api_and_read_only_authorization():
    requests = []
    async def handler(request):
        requests.append(request)
        page = int(request.url.params["page"])
        return httpx.Response(200, json=[{"id": 7, "name": "demo"}] if page == 1 else [])
    client = httpx.AsyncClient(transport=httpx.MockTransport(handler), base_url="https://api.github.com")
    gh = GitHubClient("fake", client)
    assert (await gh.repositories())[0]["id"] == 7
    assert requests[0].headers["authorization"] == "Bearer fake"
    assert requests[0].method == "GET"
    assert requests[0].url.params["page"] == "1"
    await client.aclose()


@pytest.mark.asyncio
async def test_file_read_decodes_mocked_contents():
    import base64
    body = {"type": "file", "encoding": "base64", "path": "src/main.py", "sha": "abc", "content": base64.b64encode(b"print('hi')").decode()}
    async def handler(_request):
        return httpx.Response(200, json=body)
    client = httpx.AsyncClient(transport=httpx.MockTransport(handler), base_url="https://api.github.com")
    gh = GitHubClient("fake", client)
    assert (await gh.read_file("org", "repo", "src/main.py"))["content"] == "print('hi')"
    await client.aclose()
