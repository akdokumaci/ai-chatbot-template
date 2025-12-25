from fastapi.testclient import TestClient
from unittest.mock import patch
from src.main import app

client = TestClient(app)


def test_health_check():
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


@patch("src.services.chat_service.chat_service.process_message")
def test_chat_endpoint(mock_process):
    # Mock the service response
    mock_process.return_value = {
        "response": "Hello from AI",
        "session_id": "test-session-123",
    }

    payload = {"message": "Hello"}
    response = client.post("/api/v1/chat", json=payload)

    assert response.status_code == 200
    data = response.json()
    assert data["response"] == "Hello from AI"
    assert data["session_id"] == "test-session-123"

    # Verify service was called correctly
    mock_process.assert_called_once()
