import pytest
from unittest.mock import patch, MagicMock
from src.services.chat_service import ChatService
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage


@pytest.fixture
def mock_settings():
    with patch("src.services.chat_service.settings") as mock:
        mock.OPENAI_API_KEY = "test-key"
        mock.OPENAI_MODEL = "gpt-4-test"
        yield mock


@pytest.fixture
def mock_db_manager():
    with patch("src.services.chat_service.db_manager") as mock:
        yield mock


@pytest.fixture
def mock_llm_class():
    with patch("src.services.chat_service.ChatOpenAI") as mock:
        yield mock


@pytest.mark.asyncio
async def test_process_message_with_history(
    mock_settings, mock_db_manager, mock_llm_class
):
    # Setup mocks
    mock_llm_instance = mock_llm_class.return_value
    mock_llm_instance.invoke.return_value = AIMessage(content="I am an AI")

    # Mock history
    mock_db_manager.get_chat_history.return_value = [
        {"userMessage": "Hi", "aiMessage": "Hello", "timestamp": "2023-01-01T00:00:00"},
        {
            "userMessage": "How are you?",
            "aiMessage": "Good",
            "timestamp": "2023-01-01T00:01:00",
        },
    ]

    # Mock container for saving
    mock_container = MagicMock()
    mock_db_manager.get_container.return_value = mock_container

    # Initialize service
    service = ChatService()

    # Call method
    session_id = "test-session"
    result = await service.process_message("What is Python?", session_id)

    # Assertions
    assert result["response"] == "I am an AI"
    assert result["session_id"] == session_id

    # Verify history retrieval
    mock_db_manager.get_chat_history.assert_called_once_with(session_id)

    # Verify LLM call arguments
    # We expect: [SystemMessage, HumanMessage(Hi), AIMessage(Hello), HumanMessage(How are you?), AIMessage(Good), HumanMessage(What is Python?)]
    call_args = mock_llm_instance.invoke.call_args[0][0]
    assert len(call_args) == 6
    assert isinstance(call_args[0], SystemMessage)
    assert isinstance(call_args[1], HumanMessage)
    assert call_args[1].content == "Hi"
    assert isinstance(call_args[2], AIMessage)
    assert call_args[2].content == "Hello"
    assert isinstance(call_args[5], HumanMessage)
    assert call_args[5].content == "What is Python?"

    # Verify save interaction
    mock_container.create_item.assert_called_once()
    saved_item = mock_container.create_item.call_args[1]["body"]
    assert saved_item["sessionId"] == session_id
    assert saved_item["userMessage"] == "What is Python?"
    assert saved_item["aiMessage"] == "I am an AI"


@pytest.mark.asyncio
async def test_process_message_no_history(
    mock_settings, mock_db_manager, mock_llm_class
):
    # Setup mocks
    mock_llm_instance = mock_llm_class.return_value
    mock_llm_instance.invoke.return_value = AIMessage(content="I am an AI")

    # Mock empty history
    mock_db_manager.get_chat_history.return_value = []
    mock_db_manager.get_container.return_value = MagicMock()

    service = ChatService()
    await service.process_message("Hello", "new-session")

    # Verify LLM call arguments
    # We expect: [SystemMessage, HumanMessage(Hello)]
    call_args = mock_llm_instance.invoke.call_args[0][0]
    assert len(call_args) == 2
    assert isinstance(call_args[0], SystemMessage)
    assert isinstance(call_args[1], HumanMessage)
