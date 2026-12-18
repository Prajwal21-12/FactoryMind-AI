import pytest

def test_health_endpoint():
    pytest.importorskip("fastapi")
    pytest.importorskip("pydantic_settings")
    pytest.importorskip("httpx")
    pytest.importorskip("openai")
    from fastapi.testclient import TestClient
    from app.main import app
    with TestClient(app) as client:
        response = client.get("/api/health")
        assert response.status_code == 200
        assert response.json()["status"] == "healthy"
