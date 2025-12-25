import pytest
from unittest.mock import patch, MagicMock
from fastapi.testclient import TestClient
from src.main import app

client = TestClient(app)

def test_chat_stream_endpoint():
    # We need to patch the chat_service instance directly or the class it uses
    with patch("src.services.chat_service.chat_service.llm") as mock_llm:
        # Mock astream to yield chunks
        # Since we are mocking the instance attribute 'llm' which is already instantiated in chat_service
        # We need to make sure it's not None.
        
        # However, chat_service is instantiated at module level. 
        # If OPENAI_API_KEY is not set, llm is None.
        # We should patch the whole service method or ensure llm is mocked.
        pass

# Better approach: Patch the stream_message method of the service
@patch("src.services.chat_service.chat_service.stream_message")
def test_chat_stream_endpoint_mocked_service(mock_stream):
    # Define an async generator for the mock
    async def async_gen(message, session_id):
        yield "Hello"
        yield " "
        yield "World"
    
    mock_stream.side_effect = async_gen

    payload = {"message": "Hi"}
    with client.stream("POST", "/api/v1/chat/stream", json=payload) as response:
        assert response.status_code == 200
        assert "X-Session-ID" in response.headers
        content = ""
        for chunk in response.iter_text():
            content += chunk
        assert content == "Hello World"
