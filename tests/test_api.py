from fastapi.testclient import TestClient

from resolveai.api import app

client = TestClient(app)


def test_health() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_chat_placeholder_returns_safe_handoff() -> None:
    response = client.post("/api/v1/chat", json={"customer_id": "cus_demo_001", "message": "Where is my order?"})
    assert response.status_code == 200
    assert response.json()["status"] == "handoff"
