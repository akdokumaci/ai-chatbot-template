from fastapi import Security, HTTPException, status
from fastapi.security import APIKeyHeader
from src.config import settings
from src.core.logger import logger

api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)

async def verify_api_key(api_key: str = Security(api_key_header)):
    """
    Verifies the API Key from the header.
    If API_AUTH_KEY is not set in environment, authentication is skipped (Development Mode).
    """
    if not settings.API_AUTH_KEY:
        logger.warning("API_AUTH_KEY not set. Skipping authentication.")
        return None

    if not api_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing API Key"
        )

    if api_key != settings.API_AUTH_KEY:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Invalid API Key"
        )
    
    return api_key
