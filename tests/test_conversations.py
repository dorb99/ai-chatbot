"""MongoDB addon tests - conversation history endpoints."""

from unittest.mock import patch

from fastapi.testclient import TestClient


@patch("app.core.ollama.requests.post")
def test_create_conversation(mock_post, auth_client: TestClient):
    """POST /conversations returns conversation_id."""
    mock_post.return_value.status_code = 200
    mock_post.return_value.json.return_value = {"response": "Hi"}
    mock_post.return_value.raise_for_status = lambda: None

    r = auth_client.post("/conversations")
    assert r.status_code == 201
    data = r.json()
    assert "conversation_id" in data
    assert len(data["conversation_id"]) == 24  # ObjectId hex length


def test_get_conversation_not_found(auth_client: TestClient):
    """GET /conversations/{id} returns 404 for unknown id."""
    r = auth_client.get("/conversations/507f1f77bcf86cd799439011")
    assert r.status_code == 404
    assert "not found" in r.json()["detail"].lower()


@patch("app.core.ollama.requests.post")
def test_get_conversation_history(mock_post, auth_client: TestClient):
    """GET /conversations/{id} returns messages after chat."""
    mock_post.return_value.status_code = 200
    mock_post.return_value.json.return_value = {"response": "Hello back"}
    mock_post.return_value.raise_for_status = lambda: None

    create = auth_client.post("/conversations")
    conv_id = create.json()["conversation_id"]

    r = auth_client.get(f"/conversations/{conv_id}")
    assert r.status_code == 200
    assert r.json()["conversation_id"] == conv_id
    assert r.json()["messages"] == []


@patch("app.core.ollama.requests.post")
def test_chat_with_history(mock_post, auth_client: TestClient):
    """POST /conversations/{id}/messages sends message, saves history, returns response."""
    mock_post.return_value.status_code = 200
    mock_post.return_value.json.return_value = {"response": "I am fine"}
    mock_post.return_value.raise_for_status = lambda: None

    create = auth_client.post("/conversations")
    conv_id = create.json()["conversation_id"]

    r = auth_client.post(
        f"/conversations/{conv_id}/messages",
        json={"message": "How are you?"},
    )
    assert r.status_code == 200
    assert r.json()["response"] == "I am fine"
    assert r.json()["conversation_id"] == conv_id

    hist = auth_client.get(f"/conversations/{conv_id}")
    msgs = hist.json()["messages"]
    assert len(msgs) == 2
    assert msgs[0]["role"] == "user" and msgs[0]["content"] == "How are you?"
    assert msgs[1]["role"] == "assistant" and msgs[1]["content"] == "I am fine"


def test_chat_with_history_not_found(auth_client: TestClient):
    """POST /conversations/{id}/messages returns 404 for unknown conversation."""
    r = auth_client.post(
        "/conversations/507f1f77bcf86cd799439011/messages",
        json={"message": "hello"},
    )
    assert r.status_code == 404
