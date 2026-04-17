"""MongoDB repository for conversations."""

from bson import ObjectId

from app.addons.mongodb.client import get_database
from app.addons.mongodb.models import conversation_doc, message_doc


# ──────────────────────────────────────────────────────────────────────
# APPROACH A (active): Embedded messages inside the conversation doc.
# ──────────────────────────────────────────────────────────────────────

def start_conversation(user_id: str | None = None) -> str:
    """Create a new conversation and return its ID."""
    db = get_database()
    col = db["conversations"]
    doc = conversation_doc(user_id=user_id)
    result = col.insert_one(doc)
    return str(result.inserted_id)


def save_message(
    conversation_id: str,
    role: str,
    content: str,
) -> None:
    """Append a message to a conversation."""
    db = get_database()
    col = db["conversations"]
    msg = message_doc(role=role, content=content)
    col.update_one(
        {"_id": ObjectId(conversation_id)},
        {"$push": {"messages": msg}, "$set": {"updated_at": msg["created_at"]}},
    )


def get_conversation(conversation_id: str) -> list[dict] | None:
    """Get all messages in a conversation."""
    db = get_database()
    col = db["conversations"]
    doc = col.find_one({"_id": ObjectId(conversation_id)})
    if not doc:
        return None
    return doc.get("messages", [])


# ──────────────────────────────────────────────────────────────────────
# APPROACH B (commented out): Separate "messages" collection.
#
# Each message lives in its own document in a "messages" collection and
# references the conversation via conversation_id.  This scales better
# when conversations grow very large (MongoDB's 16 MB document limit)
# and allows independent queries on messages (e.g. full-text search).
#
# To switch: comment out Approach A above, uncomment below, and do the
# same in models.py.
# ──────────────────────────────────────────────────────────────────────

def start_conversation(user_id: str | None = None) -> str:
    """Create a new conversation and return its ID."""
    db = get_database()
    col = db["conversations"]
    doc = conversation_doc(user_id=user_id)
    result = col.insert_one(doc)
    return str(result.inserted_id)


def save_message(
    conversation_id: str,
    role: str,
    content: str,
) -> None:
    """Insert a message document into the separate messages collection."""
    db = get_database()
    msg = message_doc(conversation_id, role=role, content=content)
    db["messages"].insert_one(msg)

    db["conversations"].update_one(
        {"_id": ObjectId(conversation_id)},
        {"$set": {"updated_at": msg["created_at"]}},
    )


def get_conversation(conversation_id: str) -> list[dict] | None:
    """Get all messages for a conversation from the messages collection."""
    db = get_database()

    conv = db["conversations"].find_one({"_id": ObjectId(conversation_id)})
    if not conv:
        return None

    cursor = db["messages"].find(
        {"conversation_id": ObjectId(conversation_id)},
    ).sort("created_at", 1)

    return [
        {"role": m["role"], "content": m["content"], "created_at": m["created_at"]}
        for m in cursor
    ]
