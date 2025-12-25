# User Stories & Tasks

## Story 1: Streaming Responses
**As a** user,
**I want** to see the AI's response appear in real-time (streamed),
**So that** the application feels responsive and I don't have to wait for the full answer to be generated.

**Tasks**:
- [x] Update `ChatService` to support streaming callbacks or async generators.
- [x] Create a new API endpoint `/chat/stream` (or update existing) to return `StreamingResponse`.
- [x] Update tests to handle streaming responses.

## Story 2: API Security
**As a** developer,
**I want** to secure the API endpoints with an API Key,
**So that** unauthorized users cannot consume my OpenAI credits or access data.

**Tasks**:
- [x] Implement API Key dependency in FastAPI.
- [x] Add `API_KEY` to configuration.
- [x] Apply security dependency to routes.

## Story 3: Local RAG Implementation
**As a** user,
**I want** to upload a document and have the chatbot answer questions about it,
**So that** the "Contextual" part of the chatbot is functional out-of-the-box.

**Tasks**:
- [x] Add `langchain-community` and `faiss-cpu` dependencies.
- [x] Implement `VectorRetrievalService` using FAISS.
- [x] Create an ingestion endpoint `/ingest` to upload and index files.
