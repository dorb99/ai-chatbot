"""Chat API tests. Uses in-memory MongoDB and mocks Ollama."""

import pytest
from unittest.mock import patch

from fastapi.testclient import TestClient


def test_health(client: TestClient):
    """Health endpoint returns ok."""
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}


def test_chat_requires_auth_when_enabled(client: TestClient):
    """Chat returns 401 when AUTH_ENABLED and no token."""
    r = client.post("/chat", json={"message": "hello"})
    assert r.status_code == 401
    assert "auth" in r.json()["detail"].lower() or "token" in r.json()["detail"].lower()


def test_chat_requires_message(auth_client: TestClient):
    """Chat validates request body - empty message rejected."""
    r = auth_client.post("/chat", json={})
    assert r.status_code == 422


def test_chat_rejects_empty_message(auth_client: TestClient):
    """Chat rejects empty string message."""
    r = auth_client.post("/chat", json={"message": ""})
    assert r.status_code == 422


def test_chat_rejects_message_too_long(auth_client: TestClient):
    """Chat rejects message over 10000 chars."""
    r = auth_client.post("/chat", json={"message": "x" * 10001})
    assert r.status_code == 422


@patch("app.core.ollama.requests.post")
def test_chat_accepts_valid_request(mock_post, auth_client: TestClient):
    """Chat returns AI response when Ollama is available (mocked)."""
    mock_post.return_value.status_code = 200
    mock_post.return_value.json.return_value = {"response": "Hello!"}
    mock_post.return_value.raise_for_status = lambda: None

    r = auth_client.post("/chat", json={"message": "Say hello in one word"})
    assert r.status_code == 200
    data = r.json()
    assert "response" in data
    assert data["response"] == "Hello!"


@patch("app.core.ollama.requests.post")
def test_chat_returns_500_on_ollama_error(mock_post, auth_client: TestClient):
    """Chat returns 500 when Ollama raises."""
    mock_post.side_effect = Exception("Connection refused")

    r = auth_client.post("/chat", json={"message": "hello"})
    assert r.status_code == 500
    assert "Connection refused" in r.json()["detail"]
