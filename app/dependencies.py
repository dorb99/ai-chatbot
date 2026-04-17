"""Shared dependencies - bridges core and addons."""

from fastapi import Request

from app.config import settings


async def get_optional_user(request: Request):
    """
    Return current user when AUTH_ENABLED, else None.
    Used by chat route to optionally require authentication.
    """
    if not settings.AUTH_ENABLED:
        return None
    from app.addons.auth import verify_token_from_request

    return await verify_token_from_request(request)
