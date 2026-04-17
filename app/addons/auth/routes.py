"""Auth addon routes - register and login."""

from fastapi import APIRouter, Depends, HTTPException

from app.addons.auth.jwt import create_token, hash_password, verify_password
from app.addons.auth.models import TokenResponse, UserCreate, UserLogin, UserResponse
from app.addons.auth.service import get_current_user
from app.addons.auth.user_repo import create_user, get_user_by_email
from app.config import settings

router = APIRouter()


def _ensure_mongodb() -> None:
    """Auth requires MongoDB for user storage."""
    if not settings.MONGODB_ENABLED:
        raise HTTPException(
            status_code=500,
            detail="Auth addon requires MongoDB. Set MONGODB_ENABLED=true.",
        )


@router.post("/register", response_model=TokenResponse)
def register(data: UserCreate) -> TokenResponse:
    """Register a new user and return JWT."""
    _ensure_mongodb()
    if get_user_by_email(data.email):
        raise HTTPException(status_code=400, detail="Email already registered")
    user_id = create_user(data.email, hash_password(data.password))
    token = create_token(user_id)
    return TokenResponse(access_token=token)


@router.post("/login", response_model=TokenResponse)
def login(data: UserLogin) -> TokenResponse:
    """Login and return JWT."""
    _ensure_mongodb()
    user = get_user_by_email(data.email)
    if not user or not verify_password(data.password, user["password_hash"]):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    token = create_token(str(user["_id"]))
    return TokenResponse(access_token=token)


@router.get("/me", response_model=UserResponse)
async def me(user=Depends(get_current_user)) -> UserResponse:
    """
    Return the currently authenticated user.

    This is a simple example of using the get_current_user dependency.
    """
    return UserResponse(
        id=str(user["_id"]),
        email=user["email"],
        created_at=user["created_at"],
    )
