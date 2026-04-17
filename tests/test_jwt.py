"""JWT and password utilities - unit tests."""

import pytest
import jwt
from datetime import datetime, timedelta, timezone
from unittest.mock import patch

from app.addons.auth.jwt import (
    hash_password,
    verify_password,
    create_token,
    verify_token,
)


def test_hash_password_returns_non_empty():
    """hash_password returns a string."""
    h = hash_password("secret123")
    assert isinstance(h, str)
    assert len(h) > 0


def test_hash_password_different_each_call():
    """Same password hashes to different values (bcrypt salt)."""
    h1 = hash_password("same")
    h2 = hash_password("same")
    assert h1 != h2


def test_verify_password_valid():
    """verify_password returns True for correct password."""
    h = hash_password("mypass")
    assert verify_password("mypass", h) is True


def test_verify_password_invalid():
    """verify_password returns False for wrong password."""
    h = hash_password("mypass")
    assert verify_password("wrong", h) is False


def test_create_token_returns_jwt():
    """create_token returns a non-empty string."""
    token = create_token("user-123")
    assert isinstance(token, str)
    assert len(token) > 0


def test_create_token_decodable():
    """create_token produces valid JWT with sub and exp."""
    token = create_token("user-456")
    payload = jwt.decode(
        token,
        "test-secret-key-for-pytest",
        algorithms=["HS256"],
    )
    assert payload["sub"] == "user-456"
    assert "exp" in payload


def test_verify_token_valid():
    """verify_token returns subject for valid token."""
    token = create_token("user-789")
    user_id = verify_token(token)
    assert user_id == "user-789"


def test_verify_token_expired():
    """verify_token raises ExpiredSignatureError for expired token."""
    from datetime import datetime, timedelta, timezone

    payload = {"sub": "user-x", "exp": datetime.now(timezone.utc) - timedelta(minutes=1)}
    token = jwt.encode(
        payload,
        "test-secret-key-for-pytest",
        algorithm="HS256",
    )
    with pytest.raises(jwt.ExpiredSignatureError):
        verify_token(token)


def test_verify_token_invalid():
    """verify_token raises InvalidTokenError for bad token."""
    with pytest.raises(jwt.InvalidTokenError):
        verify_token("not.a.valid.jwt")


def test_verify_token_wrong_secret():
    """verify_token raises for token signed with different secret."""
    token = create_token("user-y")
    payload = {"sub": "user-y", "exp": 9999999999}  # far future
    bad_token = jwt.encode(payload, "different-secret", algorithm="HS256")
    with pytest.raises(jwt.InvalidTokenError):
        verify_token(bad_token)
