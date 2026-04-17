"""MongoDB addon routes - conversation history."""

from fastapi import APIRouter, HTTPException

from app.addons.mongodb import get_conversation, save_message, start_conversation
from app.core.chat import get_chat_service
from app.schemas.chat import ChatRequest, ChatResponse

router = APIRouter()

@router.post("", status_code=201)
def create_conversation() -> dict:
    """Start a new conversation. Returns conversation_id."""
    conv_id = start_conversation(user_id=None)
    return {"conversation_id": conv_id}


@router.get("/{conversation_id}")
def get_history(conversation_id: str) -> dict:
    """Get message history for a conversation."""
    messages = get_conversation(conversation_id)
    if messages is None:
        raise HTTPException(status_code=404, detail="Conversation not found")
    return {"conversation_id": conversation_id, "messages": messages}


@router.post("/{conversation_id}/messages", response_model=ChatResponse)
def chat_with_history(conversation_id: str, request: ChatRequest) -> ChatResponse:
    """Send a message in a conversation and get AI response. Saves to history."""
    messages = get_conversation(conversation_id)
    if messages is None:
        raise HTTPException(status_code=404, detail="Conversation not found")

    # Build context from history
    context = [{"role": m["role"], "content": m["content"]} for m in messages]

    service = get_chat_service()
    response_text = service.chat(request.message, context=context)

    # Save user message and AI response
    save_message(conversation_id, "user", request.message)
    save_message(conversation_id, "assistant", response_text)

    return ChatResponse(response=response_text, conversation_id=conversation_id)
