"""Pytest configuration - use in-memory MongoDB (mongomock) for all tests."""

import os

import mongomock
import pytest

# Set env before any app import - tests use MongoDB + Auth, no Redis
os.environ.setdefault("MONGODB_ENABLED", "true")
os.environ.setdefault("AUTH_ENABLED", "true")
os.environ.setdefault("REDIS_ENABLED", "false")
os.environ.setdefault("JWT_SECRET", "test-secret-key-for-pytest")
os.environ.setdefault("MONGODB_URI", "mongodb://localhost:27017")

# Patch PyMongo to use mongomock (in-memory) - must run before app imports
import pymongo

pymongo.MongoClient = mongomock.MongoClient

from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture
def client() -> TestClient:
    """Unauthenticated TestClient."""
    return TestClient(app)


@pytest.fixture
def auth_client(client: TestClient) -> TestClient:
    """TestClient with registered user and Bearer token in headers."""
    client.post("/auth/register", json={"email": "test@example.com", "password": "testpass123"})
    r = client.post("/auth/login", json={"email": "test@example.com", "password": "testpass123"})
    token = r.json()["access_token"]
    client.headers = {"Authorization": f"Bearer {token}"}
    return client


@pytest.fixture(autouse=True)
def _clear_mongo():
    """Clear MongoDB collections between tests for isolation."""
    db = app.state.mongodb_db
    if db:
        for name in ["users", "conversations"]:
            try:
                db[name].delete_many({})
            except Exception:
                pass
    yield
