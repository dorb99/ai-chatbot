"""MongoDB client and connection management."""

from pymongo import MongoClient
from pymongo.database import Database

from app.config import settings


_client: MongoClient | None = None
_db: Database | None = None


def init_mongodb(app) -> None:
    """Connect to MongoDB and store client on app.state."""
    global _client, _db
    uri = settings.MONGODB_URI
    # Local: mongodb://localhost:27017
    # Atlas example: mongodb+srv://user:pass@cluster.mongodb.net/chatbot
    _client = MongoClient(uri)
    # Use "chatbot" db - URI may not include db name for local mongodb://localhost:27017
    _db = _client.get_database("chatbot")
    app.state.mongodb_client = _client
    app.state.mongodb_db = _db


def get_database() -> Database:
    """Get the MongoDB database. Raises if not initialized."""
    if _db is None:
        raise RuntimeError("MongoDB not initialized")
    return _db
