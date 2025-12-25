from fastapi import APIRouter, HTTPException, Depends, UploadFile, File
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from src.services.chat_service import chat_service
from src.core.security import verify_api_key
from typing import Optional
import uuid
from langchain_core.documents import Document
from pypdf import PdfReader
import io

# set up logger
import logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)



router = APIRouter()


class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = None


class ChatResponse(BaseModel):
    response: str
    session_id: str


@router.post("/chat", response_model=ChatResponse, dependencies=[Depends(verify_api_key)])
async def chat_endpoint(request: ChatRequest):
    """
    Send a message to the chatbot.
    """
    result = await chat_service.process_message(request.message, request.session_id)

    if "error" in result:
        raise HTTPException(status_code=500, detail=str(result["error"]))

    return ChatResponse(response=str(result["response"]), session_id=str(result["session_id"]))


@router.get("/health")
async def health_check():
    return {"status": "healthy"}


@router.post("/chat/stream", dependencies=[Depends(verify_api_key)])
async def chat_stream_endpoint(request: ChatRequest):
    """
    Stream a message from the chatbot.
    Returns the answer as a stream of text.
    The Session ID is returned in the 'X-Session-ID' header.
    """
    session_id = request.session_id or str(uuid.uuid4())

    return StreamingResponse(
        chat_service.stream_message(request.message, session_id),
        media_type="text/plain",
        headers={"X-Session-ID": session_id}
    )


@router.post("/ingest", dependencies=[Depends(verify_api_key)])
async def ingest_document(file: UploadFile = File(...)):
    """
    Upload and ingest a document (PDF or TXT) into the vector store.
    """
    if not file.filename:
        raise HTTPException(status_code=400, detail="No filename provided")

    content = ""
    if file.filename.endswith(".pdf"):
        try:
            pdf_bytes = await file.read()
            pdf_reader = PdfReader(io.BytesIO(pdf_bytes))
            for page in pdf_reader.pages:
                content += page.extract_text() + "\n"
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Failed to parse PDF: {str(e)}")
    elif file.filename.endswith(".txt") or file.filename.endswith(".md"):
        content_bytes = await file.read()
        content = content_bytes.decode("utf-8")
    else:
        raise HTTPException(status_code=400, detail="Unsupported file type. Use PDF, TXT, or MD.")

    if not content.strip():
        raise HTTPException(status_code=400, detail="File is empty")

    # Create a Document object
    doc = Document(page_content=content, metadata={"source": file.filename})
    
    # Add to vector store via chat_service's retrieval service
    await chat_service.retrieval_service.add_documents([doc])
    logger.info(f"Document {file.filename} ingested successfully.")
    return {"status": "success", "filename": file.filename, "message": "Document ingested successfully"}
