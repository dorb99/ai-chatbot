"""User persistence - requires MongoDB addon."""

from datetime import datetime, timezone

from bson import ObjectId

from app.addons.mongodb.client import get_database


def create_user(email: str, password_hash: str) -> str:
    """Create a user and return ID."""
    db = get_database()
    col = db["users"]
    # Basic user document for this teaching project.
    # You can extend this later with more fields (e.g. username).
    doc = {
        "email": email,
        "password_hash": password_hash,
        "created_at": datetime.now(timezone.utc),
    }
    result = col.insert_one(doc)
    return str(result.inserted_id)


def get_user_by_email(email: str) -> dict | None:
    """Find user by email."""
    db = get_database()
    col = db["users"]
    return col.find_one({"email": email})


def get_user_by_id(user_id: str) -> dict | None:
    """Find user by id."""
    db = get_database()
    col = db["users"]
    return col.find_one({"_id": ObjectId(user_id)})
