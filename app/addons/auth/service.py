"""Auth service - user storage and token verification."""

import jwt
from fastapi import Depends, HTTPException, Request
from fastapi.security import OAuth2PasswordBearer

from app.addons.auth.jwt import verify_token
from app.addons.auth.user_repo import get_user_by_id


oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


async def verify_token_from_request(request: Request) -> dict:
    """
    Extract and verify JWT from Authorization header.

    This helper is used by the teaching project to show
    a very lightweight pattern: read the header manually,
    verify the token, and return a dict with the user id.
    """
    auth = request.headers.get("Authorization")
    if not auth or not auth.startswith("Bearer "):
        raise HTTPException(
            status_code=401,
            detail="Missing or invalid authorization header",
        )
    token = auth.removeprefix("Bearer ").strip()
    try:
        user_id = verify_token(token)
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")
    return {"id": user_id}


async def get_current_user(token: str = Depends(oauth2_scheme)) -> dict:
    """
    FastAPI-style dependency that returns the current user document.

    - Reads the bearer token using OAuth2PasswordBearer
    - Verifies the JWT
    - Loads the user from MongoDB
    """
    try:
        user_id = verify_token(token)
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")

    user = get_user_by_id(user_id)
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    return user
