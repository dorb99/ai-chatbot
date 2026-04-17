"""Redis client for caching."""

import hashlib

from redis import Redis

from app.config import settings

_client: Redis | None = None
_prefix = "chatbot:"


def init_redis(app) -> None:
    """Connect to Redis and store client on app.state."""
    global _client
    _client = Redis.from_url(settings.REDIS_URL, decode_responses=True)
    app.state.redis_client = _client


def get_redis_client() -> Redis:
    """Get the Redis client. Raises if not initialized."""
    if _client is None:
        raise RuntimeError("Redis not initialized")
    return _client


def cache_key(prompt: str) -> str:
    """Generate cache key for a chat request from the full prompt."""
    h = hashlib.sha256(prompt.encode()).hexdigest()
    return f"{_prefix}chat:{h}"


def cache_get(key: str) -> str | None:
    """Get cached value. Returns None if miss."""
    client = get_redis_client()
    return client.get(key)


def cache_set(key: str, value: str, ttl: int | None = None) -> None:
    """Set cached value with optional TTL in seconds."""
    client = get_redis_client()
    ttl = ttl or settings.REDIS_CACHE_TTL_SECONDS
    client.setex(key, ttl, value)
