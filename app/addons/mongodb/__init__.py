"""MongoDB addon - Lesson 2: Persistent conversation storage."""

from app.addons.mongodb.client import get_database, init_mongodb
from app.addons.mongodb.repository import (
    get_conversation,
    save_message,
    start_conversation,
)

__all__ = [
    "init_mongodb",
    "register_mongodb_routes",
    "get_database",
    "start_conversation",
    "save_message",
    "get_conversation",
]


def register_mongodb_routes(app) -> None:
    """Register MongoDB-related API routes."""
    from app.addons.mongodb import routes

    app.include_router(routes.router, prefix="/conversations", tags=["conversations"])
