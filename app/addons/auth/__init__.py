"""Auth addon - Lesson 3: JWT authentication and user accounts."""

from app.addons.auth.jwt import create_token, verify_token
from app.addons.auth.routes import router
from app.addons.auth.service import verify_token_from_request

__all__ = [
    "register_auth_routes",
    "create_token",
    "verify_token",
    "verify_token_from_request",
]


def register_auth_routes(app) -> None:
    """Register auth routes: /register, /login."""
    app.include_router(router, prefix="/auth", tags=["auth"])
