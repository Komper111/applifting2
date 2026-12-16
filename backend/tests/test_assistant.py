from fastapi.testclient import TestClient

from weather_api.main import app

client = TestClient(app)


def test_chat():
    response = client.post("/chat", json={"message": "What is the weather in Prague?"})
    assert response.status_code == 200
    assert "Prague" in response.json()["reply"]
