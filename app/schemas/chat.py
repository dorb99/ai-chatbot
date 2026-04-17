"""Chat API schemas."""

from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    """Request body for POST /chat."""

    message: str = Field(..., min_length=1, max_length=10000)


class ChatResponse(BaseModel):
    """Response from POST /chat."""

    response: str
    conversation_id: str | None = None  # Set when MongoDB addon is enabled
