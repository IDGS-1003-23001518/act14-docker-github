from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_root_returns_api_message_and_version():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {
        "mensaje": "API versión 2 lista en GitHub Container Registry",
        "version": "2.0.0",
    }


def test_version_endpoint():
    response = client.get("/version")
    assert response.status_code == 200
    assert response.json() == {"version": "2.0.0"}


def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "version": "2.0.0"}
