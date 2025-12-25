from azure.cosmos import CosmosClient, PartitionKey
from src.config import settings
from src.core.logger import logger


class DatabaseManager:
    def __init__(self):
        self.client = None
        self.database = None
        self.container = None

    def connect(self):
        if not settings.COSMOS_ENDPOINT or not settings.COSMOS_KEY:
            logger.warning(
                "Cosmos DB credentials not found. Database features will be disabled."
            )
            return

        try:
            self.client = CosmosClient(settings.COSMOS_ENDPOINT, settings.COSMOS_KEY)
            self.database = self.client.create_database_if_not_exists(
                id=settings.COSMOS_DATABASE_NAME
            )

            # Create container with partition key
            # Using /sessionId as partition key for chat history
            self.container = self.database.create_container_if_not_exists(
                id=settings.COSMOS_CONTAINER_NAME,
                partition_key=PartitionKey(path="/sessionId"),
                offer_throughput=400,
            )
            logger.info(f"Connected to Cosmos DB: {settings.COSMOS_DATABASE_NAME}")
        except Exception as e:
            logger.error(f"Error connecting to Cosmos DB: {str(e)}")

    def get_container(self):
        if not self.container:
            self.connect()
        return self.container

    def get_chat_history(self, session_id: str, limit: int = 10):
        """Retrieve chat history for a specific session."""
        container = self.get_container()
        if not container:
            return []

        query = "SELECT * FROM c WHERE c.sessionId = @session_id ORDER BY c.timestamp DESC OFFSET 0 LIMIT @limit"
        parameters = [
            {"name": "@session_id", "value": session_id},
            {"name": "@limit", "value": limit},
        ]

        try:
            items = list(
                container.query_items(
                    query=query,
                    parameters=parameters,
                    enable_cross_partition_query=False,
                )
            )
            # Return in chronological order (oldest first) for the LLM
            return sorted(items, key=lambda x: x["timestamp"])
        except Exception as e:
            logger.error(f"Error retrieving chat history: {e}")
            return []


db_manager = DatabaseManager()
