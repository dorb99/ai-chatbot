"""ChatService and ChatCache - unit tests with mocked Ollama."""

from unittest.mock import MagicMock, patch

import pytest

from app.core.chat import ChatService, ChatCache
from app.core.ollama import OllamaClient


def test_build_prompt_no_context():
    """_build_prompt returns message when context is None."""
    svc = ChatService()
    assert svc._build_prompt("hello", None) == "hello"


def test_build_prompt_empty_context():
    """_build_prompt returns message when context is empty."""
    svc = ChatService()
    assert svc._build_prompt("hello", []) == "hello"


def test_build_prompt_with_context():
    """_build_prompt includes prior messages."""
    svc = ChatService()
    ctx = [
        {"role": "user", "content": "Hi"},
        {"role": "assistant", "content": "Hello!"},
    ]
    result = svc._build_prompt("Bye", ctx)
    assert "user: Hi" in result
    assert "assistant: Hello!" in result
    assert "user: Bye" in result


def test_build_prompt_truncates_to_10():
    """_build_prompt uses only last 10 messages."""
    svc = ChatService()
    ctx = [{"role": "user", "content": f"msg{i}"} for i in range(15)]
    result = svc._build_prompt("new", ctx)
    assert "msg5" in result
    assert "msg14" in result
    assert "msg0" not in result
    assert "msg4" not in result


def test_cache_key_no_cache():
    """_cache_key returns empty when no cache."""
    svc = ChatService(cache=None)
    assert svc._cache_key("anything") == ""


@patch("app.core.chat.get_ollama_client")
def test_chat_returns_ollama_response(mock_get_client):
    """chat returns Ollama response when cache miss."""
    mock_ollama = MagicMock(spec=OllamaClient)
    mock_ollama.generate.return_value = "Mocked reply"
    mock_get_client.return_value = mock_ollama

    svc = ChatService(cache=None)
    result = svc.chat("hello")
    assert result == "Mocked reply"
    mock_ollama.generate.assert_called_once()


@patch("app.core.chat.get_ollama_client")
def test_chat_uses_cache_hit(mock_get_client):
    """chat returns cached value without calling Ollama."""
    mock_ollama = MagicMock()

    class HitCache(ChatCache):
        def get(self, key):
            return "from-cache"

    svc = ChatService(cache=HitCache())
    svc._ollama = mock_ollama
    result = svc.chat("hello")
    assert result == "from-cache"
    mock_ollama.generate.assert_not_called()


def test_chat_cache_default_returns_none():
    """ChatCache.get returns None by default."""
    cache = ChatCache()
    assert cache.get("any") is None


def test_chat_cache_set_no_op():
    """ChatCache.set does nothing (no-op)."""
    cache = ChatCache()
    cache.set("key", "value")  # should not raise
