from urllib.parse import quote
from typing import Optional
import httpx


class GitHubClient:
    def __init__(self, token: str, client: Optional[httpx.AsyncClient] = None):
        self.token = token
        self.client = client or httpx.AsyncClient(base_url="https://api.github.com", timeout=20)
        self.owns_client = client is None

    async def request(self, method: str, path: str, **kwargs):
        response = await self.client.request(method, path, headers={
            "Authorization": f"Bearer {self.token}",
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
        }, **kwargs)
        response.raise_for_status()
        return response.json()

    async def repositories(self):
        repositories = []
        page = 1
        while True:
            result = await self.request("GET", "/user/repos", params={"sort": "updated", "per_page": 100, "visibility": "all", "page": page})
            repositories.extend(result)
            if len(result) < 100:
                break
            page += 1
        return repositories

    async def import_repository(self, owner: str, repo: str):
        metadata = await self.request("GET", f"/repos/{quote(owner, safe='')}/{quote(repo, safe='')}")
        tree = await self.request("GET", f"/repos/{quote(owner, safe='')}/{quote(repo, safe='')}/git/trees/{quote(metadata['default_branch'], safe='')}", params={"recursive": "1"})
        return {"metadata": metadata, "tree": tree.get("tree", []), "truncated": tree.get("truncated", False)}

    async def read_file(self, owner: str, repo: str, path: str, ref: Optional[str] = None):
        result = await self.request("GET", f"/repos/{quote(owner, safe='')}/{quote(repo, safe='')}/contents/{quote(path, safe='/')}", params={"ref": ref} if ref else {})
        if result.get("type") != "file" or result.get("encoding") != "base64":
            raise ValueError("Selected path is not a text file")
        import base64
        content = base64.b64decode(result["content"].replace("\n", ""))
        if len(content) > 1_000_000 or b"\x00" in content:
            raise ValueError("File is binary or exceeds the 1 MB limit")
        try:
            decoded = content.decode("utf-8")
        except UnicodeDecodeError as exc:
            raise ValueError("File is not valid UTF-8 text") from exc
        return {"path": result["path"], "content": decoded, "sha": result["sha"]}

    async def close(self):
        if self.owns_client:
            await self.client.aclose()
