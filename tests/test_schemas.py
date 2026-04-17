"""Pydantic schema validation tests."""

import pytest
from pydantic import ValidationError

from app.schemas.chat import ChatRequest, ChatResponse
from app.addons.auth.models import UserCreate, UserLogin, TokenResponse


class TestChatRequest:
    def test_valid(self):
        """Valid message accepted."""
        req = ChatRequest(message="hello")
        assert req.message == "hello"

    def test_empty_rejected(self):
        """Empty message raises ValidationError."""
        with pytest.raises(ValidationError):
            ChatRequest(message="")

    def test_too_long_rejected(self):
        """Message over 10000 chars raises ValidationError."""
        with pytest.raises(ValidationError):
            ChatRequest(message="x" * 10001)

    def test_missing_message(self):
        """Missing message raises ValidationError."""
        with pytest.raises(ValidationError):
            ChatRequest()


class TestChatResponse:
    def test_minimal(self):
        """Response with only required fields."""
        r = ChatResponse(response="Hi")
        assert r.response == "Hi"
        assert r.conversation_id is None

    def test_with_conversation_id(self):
        """Response with conversation_id."""
        r = ChatResponse(response="Hi", conversation_id="abc123")
        assert r.conversation_id == "abc123"


class TestUserCreate:
    def test_valid(self):
        """Valid email and password."""
        u = UserCreate(email="a@b.com", password="longenough")
        assert u.email == "a@b.com"

    def test_short_password(self):
        """Password under 6 chars rejected."""
        with pytest.raises(ValidationError):
            UserCreate(email="a@b.com", password="short")


class TestUserLogin:
    def test_valid(self):
        """Valid login."""
        u = UserLogin(email="a@b.com", password="anything")
        assert u.email == "a@b.com"


class TestTokenResponse:
    def test_default_token_type(self):
        """token_type defaults to bearer."""
        t = TokenResponse(access_token="jwt.here")
        assert t.token_type == "bearer"
