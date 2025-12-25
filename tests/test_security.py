import pytest
from unittest.mock import patch
from fastapi.testclient import TestClient
from src.main import app

client = TestClient(app)

def test_security_no_key_configured():
    # If API_AUTH_KEY is not set, it should allow access
    with patch("src.core.security.settings") as mock_settings:
        mock_settings.API_AUTH_KEY = None
        with patch("src.services.chat_service.chat_service.process_message") as mock_process:
            mock_process.return_value = {"response": "ok", "session_id": "1"}
            response = client.post("/api/v1/chat", json={"message": "hi"})
            assert response.status_code == 200

def test_security_key_configured_missing_header():
    with patch("src.core.security.settings") as mock_settings:
        mock_settings.API_AUTH_KEY = "secret"
        response = client.post("/api/v1/chat", json={"message": "hi"})
        assert response.status_code == 401

def test_security_key_configured_wrong_header():
    with patch("src.core.security.settings") as mock_settings:
        mock_settings.API_AUTH_KEY = "secret"
        response = client.post("/api/v1/chat", json={"message": "hi"}, headers={"X-API-Key": "wrong"})
        assert response.status_code == 403

def test_security_key_configured_correct_header():
    with patch("src.core.security.settings") as mock_settings:
        mock_settings.API_AUTH_KEY = "secret"
        with patch("src.services.chat_service.chat_service.process_message") as mock_process:
            mock_process.return_value = {"response": "ok", "session_id": "1"}
            response = client.post("/api/v1/chat", json={"message": "hi"}, headers={"X-API-Key": "secret"})
            assert response.status_code == 200
