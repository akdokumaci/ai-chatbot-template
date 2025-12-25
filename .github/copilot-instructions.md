# AI Coding Agent Instructions

## Project Overview
This is a RAG-based Chatbot API built with **FastAPI**, **LangChain**, and **Azure Cosmos DB**. The project follows a clean architecture pattern separating API routes, business logic (services), and infrastructure (core).

## Architecture & Core Components
- **Framework**: FastAPI (Async)
- **AI Engine**: LangChain with OpenAI (`ChatOpenAI`)
- **Database**: Azure Cosmos DB (SQL API)
- **Configuration**: `pydantic` settings + `.env` file

### Directory Structure
- `src/api/`: FastAPI routes and Pydantic models (DTOs).
- `src/core/`: Infrastructure code (Database connections, singletons).
- `src/services/`: Business logic and AI orchestration.
- `src/config.py`: Centralized configuration management.

## Critical Developer Workflows

### Dependency Management
This project uses `uv` for dependency management.
- **Install dependencies**: `uv sync`
- **Add a package**: `uv add <package>`
- **Add a dev package**: `uv add --dev <package>`

### Running the Application
Use `uv run` to execute the application:
```bash
uv run uvicorn src.main:app --reload
```
*Note: Ensure `.env` is populated with `OPENAI_API_KEY`, `COSMOS_ENDPOINT`, and `COSMOS_KEY`.*

### Running Tests
Execute tests using `pytest` via `uv`:
```bash
uv run pytest
```

### Database Interactions
- **Client**: Uses `azure.cosmos.CosmosClient`.
- **Partitioning**: The `ChatHistory` container uses `/sessionId` as the partition key. Always include `session_id` in queries for efficiency.
- **Connection**: Managed by `DatabaseManager` singleton in `src/core/database.py`.

### AI & LangChain Patterns
- **Service Layer**: All LLM interactions reside in `src/services/`.
- **Context**: The `ChatService` currently contains a placeholder for RAG context retrieval. Future implementations should integrate vector store queries here.
- **Models**: Uses `ChatOpenAI` initialized with settings from `src/config.py`.

## Coding Conventions
- **Async/Await**: Use `async def` for all route handlers and I/O bound service methods.
- **Type Hints**: Strictly use Python type hints and Pydantic models for data validation.
- **Error Handling**: Raise `HTTPException` in routes; return result dictionaries or raise specific exceptions in services.
- **Configuration**: Access environment variables ONLY through `src.config.settings`.

## Common Tasks
- **Adding a Route**: Create handler in `src/api/routes.py`, add business logic to `src/services/`, and ensure `router` is included in `src/main.py`.
- **Extending RAG**: Modify `ChatService.process_message` to replace the placeholder context with actual vector search results.
