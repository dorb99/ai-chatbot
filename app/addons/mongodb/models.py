"""MongoDB document models."""

from datetime import datetime, timezone
from typing import Any

# from bson import ObjectId  # uncomment for Approach B


# ──────────────────────────────────────────────────────────────────────
# APPROACH A (active): Embedded messages inside the conversation doc.
#   Conversation shape: { _id, user_id, messages: [...], ... }
#   The link between a message and its conversation is structural:
#   messages live inside the conversation's "messages" array, so no
#   explicit conversation_id field is needed on each message.
# ──────────────────────────────────────────────────────────────────────

# def message_doc(role: str, content: str) -> dict[str, Any]:
#     """Create a message document for storage."""
#     return {
#         "role": role,
#         "content": content,
#         "created_at": datetime.now(timezone.utc).isoformat(),
#     }


# def conversation_doc(user_id: str | None = None) -> dict[str, Any]:
#     """Create a new conversation document."""
#     return {
#         "user_id": user_id,
#         "messages": [],
#         "created_at": datetime.now(timezone.utc).isoformat(),
#         "updated_at": datetime.now(timezone.utc).isoformat(),
#     }


# ──────────────────────────────────────────────────────────────────────
# APPROACH B (commented out): Separate "messages" collection.
#   Conversation shape: { _id, user_id, created_at, updated_at }
#   Message shape:      { _id, conversation_id, role, content, created_at }
#
#   The link is an explicit "conversation_id" field on every message
#   document, pointing back to the conversation's _id.
#
# To switch:
#   1. Uncomment "from bson import ObjectId" at the top of this file.
#   2. Comment out Approach A above, uncomment Approach B below.
#   3. Do the same in repository.py.
# ──────────────────────────────────────────────────────────────────────

def message_doc(conversation_id: str, role: str, content: str) -> dict[str, Any]:
    """Create a message document for the separate messages collection."""
    return {
        "conversation_id": ObjectId(conversation_id),  # FK to conversations._id
        "role": role,
        "content": content,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }


def conversation_doc(user_id: str | None = None) -> dict[str, Any]:
    """Create a new conversation document (no embedded messages)."""
    return {
        "user_id": user_id,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "updated_at": datetime.now(timezone.utc).isoformat(),
    }
