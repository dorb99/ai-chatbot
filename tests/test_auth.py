"""Auth addon tests - register and login."""

import pytest
from fastapi.testclient import TestClient


def test_register_success(client: TestClient):
    """Register returns JWT."""
    r = client.post("/auth/register", json={"email": "new@example.com", "password": "secret123"})
    assert r.status_code == 200
    data = r.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"
    assert len(data["access_token"]) > 0


def test_register_duplicate_email(client: TestClient):
    """Register with existing email returns 400."""
    client.post("/auth/register", json={"email": "dup@example.com", "password": "pass123"})
    r = client.post("/auth/register", json={"email": "dup@example.com", "password": "other456"})
    assert r.status_code == 400
    assert "already" in r.json()["detail"].lower()


def test_register_invalid_email(client: TestClient):
    """Register with invalid email returns 422."""
    r = client.post("/auth/register", json={"email": "not-an-email", "password": "validpass123"})
    assert r.status_code == 422


def test_register_short_password(client: TestClient):
    """Register with password < 6 chars returns 422."""
    r = client.post("/auth/register", json={"email": "a@b.com", "password": "short"})
    assert r.status_code == 422


def test_login_success(client: TestClient):
    """Login returns JWT for valid credentials."""
    client.post("/auth/register", json={"email": "login@example.com", "password": "mypass123"})
    r = client.post("/auth/login", json={"email": "login@example.com", "password": "mypass123"})
    assert r.status_code == 200
    assert "access_token" in r.json()


def test_login_wrong_password(client: TestClient):
    """Login with wrong password returns 401."""
    client.post("/auth/register", json={"email": "wrong@example.com", "password": "correct123"})
    r = client.post("/auth/login", json={"email": "wrong@example.com", "password": "wrongpass"})
    assert r.status_code == 401
    assert "invalid" in r.json()["detail"].lower()


def test_login_unknown_user(client: TestClient):
    """Login with unregistered email returns 401."""
    r = client.post("/auth/login", json={"email": "nobody@example.com", "password": "anypass"})
    assert r.status_code == 401


def test_me_requires_auth(client: TestClient):
    """GET /auth/me without token should return 401."""
    r = client.get("/auth/me")
    assert r.status_code == 401


def test_me_returns_current_user(auth_client: TestClient):
    """GET /auth/me returns the logged-in user info."""
    r = auth_client.get("/auth/me")
    assert r.status_code == 200
    data = r.json()
    assert "id" in data
    assert data["email"] == "test@example.com"
    # created_at should be present and parseable as a string timestamp
    assert "created_at" in data
