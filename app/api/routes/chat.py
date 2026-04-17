"""Chat endpoint - core MVP."""

from fastapi import APIRouter, Depends, HTTPException

from app.config import settings
from app.core.chat import get_chat_service
from app.dependencies import get_optional_user
from app.schemas.chat import ChatRequest, ChatResponse

router = APIRouter(prefix="/chat", tags=["chat"])


@router.post("", response_model=ChatResponse)
async def chat(
    request: ChatRequest,
    user=Depends(get_optional_user),
) -> ChatResponse:
    """
    Send a message to the AI and get a response.

    This is the core chatbot endpoint. Addons (MongoDB, Auth, Redis)
    extend this behavior when enabled.
    """
    if settings.AUTH_ENABLED and user is None:
        raise HTTPException(status_code=401, detail="Authentication required")
    try:
        service = get_chat_service()
        response_text = service.chat(request.message)
        return ChatResponse(response=response_text)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e)) from e
