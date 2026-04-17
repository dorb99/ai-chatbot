"""MongoDB repository - unit tests with in-memory MongoDB (mongomock)."""

from bson import ObjectId

from app.addons.mongodb.repository import start_conversation, save_message, get_conversation


def test_start_conversation():
    """start_conversation returns valid ObjectId string."""
    conv_id = start_conversation(user_id=None)
    assert isinstance(conv_id, str)
    assert len(conv_id) == 24
    assert all(c in "0123456789abcdef" for c in conv_id.lower())


def test_save_message():
    """save_message appends to conversation."""
    conv_id = start_conversation()
    save_message(conv_id, "user", "Hello")
    save_message(conv_id, "assistant", "Hi there")

    msgs = get_conversation(conv_id)
    assert len(msgs) == 2
    assert msgs[0]["role"] == "user" and msgs[0]["content"] == "Hello"
    assert msgs[1]["role"] == "assistant" and msgs[1]["content"] == "Hi there"


def test_get_conversation_empty():
    """get_conversation returns empty list for new conversation."""
    conv_id = start_conversation()
    msgs = get_conversation(conv_id)
    assert msgs == []


def test_get_conversation_not_found():
    """get_conversation returns None for unknown id."""
    fake_id = str(ObjectId())
    result = get_conversation(fake_id)
    assert result is None


def test_conversation_doc_has_timestamps():
    """Saved messages have created_at."""
    conv_id = start_conversation()
    save_message(conv_id, "user", "test")
    msgs = get_conversation(conv_id)
    assert "created_at" in msgs[0]
