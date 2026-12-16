from fastapi.testclient import TestClient
from app.main import app


def test_oauth_callback_rejects_invalid_state():
    client = TestClient(app)
    client.get("/auth/github/login")
    response = client.get("/auth/github/callback?code=fake&state=wrong")
    assert response.status_code == 400
    assert response.json()["detail"] == "Invalid or expired OAuth state"


def test_repository_routes_require_github_session():
    response = TestClient(app).get("/api/github/repositories")
    assert response.status_code == 401
