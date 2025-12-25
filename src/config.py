import os
from dotenv import load_dotenv

load_dotenv()


class Settings:
    # App Settings
    APP_NAME = "AI Contextual Chatbot"
    VERSION = "1.0.0"
    API_AUTH_KEY = os.getenv("API_AUTH_KEY")

    # OpenAI Settings
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
    OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o")

    # Azure Cosmos DB Settings
    COSMOS_ENDPOINT = os.getenv("COSMOS_ENDPOINT")
    COSMOS_KEY = os.getenv("COSMOS_KEY")
    COSMOS_DATABASE_NAME = os.getenv("COSMOS_DATABASE_NAME", "ChatBotDB")
    COSMOS_CONTAINER_NAME = os.getenv("COSMOS_CONTAINER_NAME", "ChatHistory")


settings = Settings()
