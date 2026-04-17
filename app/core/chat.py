"""Chat service - coordinates between Ollama and optional addons."""

from app.core.ollama import get_ollama_client


class ChatCache:
    """Optional cache interface - Redis addon provides implementation."""

    def get(self, key: str) -> str | None:
        return None

    def set(self, key: str, value: str) -> None:
        pass


class ChatService:
    """Handles chat logic. Addons can extend behavior via composition."""

    def __init__(self, cache: ChatCache | None = None) -> None:
        self._ollama = get_ollama_client()
        self._cache = cache

    def _build_prompt(self, message: str, context: list[dict] | None) -> str:
        """Build prompt from message and optional context."""
        if not context:
            return message
        parts = []
        for msg in context[-10:]:
            role = msg.get("role", "user")
            content = msg.get("content", "")
            parts.append(f"{role}: {content}")
        parts.append(f"user: {message}")
        return "\n".join(parts)

    def _cache_key(self, prompt: str) -> str:
        """Generate cache key from prompt."""
        if not self._cache:
            return ""
        from app.addons.redis.client import cache_key

        return cache_key(prompt)

    def chat(self, message: str, context: list[dict] | None = None) -> str:
        """
        Get AI response for a message. Uses cache when Redis addon is enabled.

        Args:
            message: The user's message.
            context: Optional list of prior messages (for addons like MongoDB/Redis).

        Returns:
            The AI's response text.
        """
        prompt = self._build_prompt(message, context)

        # Check cache (Lesson 4 - Redis)
        if self._cache:
            key = self._cache_key(prompt)
            if key:
                cached = self._cache.get(key)
                if cached is not None:
                    return cached

        response = self._ollama.generate(prompt)

        # Store in cache
        if self._cache:
            key = self._cache_key(prompt)
            if key:
                self._cache.set(key, response)

        return response


def get_chat_service() -> ChatService:
    """Factory for ChatService. Injects Redis cache when enabled."""
    cache: ChatCache | None = None
    from app.config import settings

    if settings.REDIS_ENABLED:
        try:
            from app.addons.redis.client import cache_get, cache_set, get_redis_client
            from app.config import settings as s

            client = get_redis_client()

            class RedisCache(ChatCache):
                def get(self, key: str) -> str | None:
                    return cache_get(key)

                def set(self, key: str, value: str) -> None:
                    cache_set(key, value, ttl=s.REDIS_CACHE_TTL_SECONDS)

            cache = RedisCache()
        except RuntimeError:
            pass  # Redis not initialized
    return ChatService(cache=cache)
