"""Redis addon - Lesson 4: Caching for performance."""

from app.addons.redis.client import get_redis_client, init_redis

__all__ = ["init_redis", "get_redis_client"]


def register_redis(app) -> None:
    """Initialize Redis on app startup. Called from main.py when REDIS_ENABLED."""
    init_redis(app)
