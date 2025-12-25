from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage, AIMessage, BaseMessage
from src.config import settings
from src.core.database import db_manager
from src.services.retrieval_service import RetrievalService, PlaceholderRetrievalService, LocalRetrievalService
import uuid
from datetime import datetime, timezone
from typing import Optional, List, Dict, Any


class ChatService:
    def __init__(self, retrieval_service: Optional[RetrievalService] = None):
        # Initialize LLM
        # Note: This requires OPENAI_API_KEY to be set
        if settings.OPENAI_API_KEY:
            self.llm = ChatOpenAI(
                model=settings.OPENAI_MODEL,
                temperature=0.7,
                api_key=settings.OPENAI_API_KEY,
            )
        else:
            self.llm = None
        
        # Use LocalRetrievalService if available (and no specific service provided)
        # Fallback to Placeholder if OpenAI key is missing (which LocalRetrievalService checks too, but good to be explicit)
        if retrieval_service:
            self.retrieval_service = retrieval_service
        elif settings.OPENAI_API_KEY:
             self.retrieval_service = LocalRetrievalService()
        else:
            self.retrieval_service = PlaceholderRetrievalService()

    async def process_message(self, message: str, session_id: Optional[str] = None) -> Dict[str, Any]:
        if not self.llm:
            return {
                "response": "Error: OpenAI API Key not configured.",
                "session_id": session_id or "unknown",
            }

        if not session_id:
            session_id = str(uuid.uuid4())

        # 1. Retrieve Context
        context = await self.retrieval_service.retrieve_context(message)

        # 2. Retrieve Chat History
        history_messages: List[BaseMessage] = []
        if session_id:
            stored_history = db_manager.get_chat_history(session_id)
            for item in stored_history:
                history_messages.append(HumanMessage(content=item["userMessage"]))
                history_messages.append(AIMessage(content=item["aiMessage"]))

        # 3. Construct Prompt
        system_prompt = SystemMessage(
            content=f"""
        You are a helpful AI assistant. 
        Use the following context to answer the user's question if relevant:
        {context}
        """
        )

        user_message = HumanMessage(content=message)

        messages = [system_prompt] + history_messages + [user_message]

        # 4. Call LLM
        try:
            response = self.llm.invoke(messages)
            ai_response = response.content
        except Exception as e:
            return {"error": str(e)}

        # 5. Save to History (Cosmos DB)
        self._save_interaction(session_id, message, ai_response)

        return {"response": ai_response, "session_id": session_id}

    async def stream_message(self, message: str, session_id: Optional[str] = None):
        if not self.llm:
            yield "Error: OpenAI API Key not configured."
            return

        if not session_id:
            session_id = str(uuid.uuid4())

        # 1. Retrieve Context
        context = await self.retrieval_service.retrieve_context(message)

        # 2. Retrieve Chat History
        history_messages: List[BaseMessage] = []
        if session_id:
            stored_history = db_manager.get_chat_history(session_id)
            for item in stored_history:
                history_messages.append(HumanMessage(content=item["userMessage"]))
                history_messages.append(AIMessage(content=item["aiMessage"]))

        # 3. Construct Prompt
        system_prompt = SystemMessage(
            content=f"""
        You are a helpful AI assistant. 
        Use the following context to answer the user's question if relevant:
        {context}
        """
        )

        user_message = HumanMessage(content=message)
        messages = [system_prompt] + history_messages + [user_message]

        # 4. Stream LLM
        full_response = ""
        try:
            async for chunk in self.llm.astream(messages):
                content = chunk.content
                if content:
                    full_response += content
                    yield content
        except Exception as e:
            yield f"Error: {str(e)}"
            return

        # 5. Save to History (Cosmos DB)
        self._save_interaction(session_id, message, full_response)

    def _save_interaction(self, session_id: str, user_msg: str, ai_msg: str):
        container = db_manager.get_container()
        if container:
            interaction = {
                "id": str(uuid.uuid4()),
                "sessionId": session_id,
                "userMessage": user_msg,
                "aiMessage": ai_msg,
                "timestamp": datetime.now(timezone.utc).isoformat(),
            }
            try:
                container.create_item(body=interaction)
            except Exception as e:
                print(f"Failed to save chat history: {e}")


chat_service = ChatService()
