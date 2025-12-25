from abc import ABC, abstractmethod
from typing import List
from langchain_community.vectorstores import FAISS
from langchain_openai import OpenAIEmbeddings
from langchain_core.documents import Document
from src.config import settings
from src.core.logger import logger
import os

class RetrievalService(ABC):
    @abstractmethod
    async def retrieve_context(self, query: str) -> str:
        """Retrieve relevant context for a given query."""
        pass
    
    @abstractmethod
    async def add_documents(self, documents: List[Document]):
        """Add documents to the knowledge base."""
        pass

class PlaceholderRetrievalService(RetrievalService):
    async def retrieve_context(self, query: str) -> str:
        return "This is a placeholder context. The user is asking about Python projects."

    async def add_documents(self, documents: List[Document]):
        pass

class LocalRetrievalService(RetrievalService):
    def __init__(self):
        if not settings.OPENAI_API_KEY:
            logger.warning("OpenAI API Key not found. RAG features will be disabled.")
            self.vector_store = None
            return

        self.embeddings = OpenAIEmbeddings(api_key=settings.OPENAI_API_KEY)
        self.index_path = "data/faiss_index"
        
        if os.path.exists(self.index_path):
            try:
                self.vector_store = FAISS.load_local(
                    self.index_path, 
                    self.embeddings,
                    allow_dangerous_deserialization=True # Safe since we created it
                )
                logger.info("Loaded existing FAISS index.")
            except Exception as e:
                logger.error(f"Failed to load FAISS index: {e}")
                self.vector_store = None
        else:
            self.vector_store = None
            logger.info("No existing FAISS index found. Waiting for documents.")

    async def retrieve_context(self, query: str) -> str:
        if not self.vector_store:
            return ""
        
        try:
            docs = self.vector_store.similarity_search(query, k=3)
            return "\n\n".join([doc.page_content for doc in docs])
        except Exception as e:
            logger.error(f"Error retrieving context: {e}")
            return ""

    async def add_documents(self, documents: List[Document]):
        if not documents:
            return
            
        if not self.vector_store:
            self.vector_store = FAISS.from_documents(documents, self.embeddings)
        else:
            self.vector_store.add_documents(documents)
            
        # Save to disk
        try:
            self.vector_store.save_local(self.index_path)
            logger.info(f"Added {len(documents)} documents to FAISS index.")
        except Exception as e:
            logger.error(f"Failed to save FAISS index: {e}")
