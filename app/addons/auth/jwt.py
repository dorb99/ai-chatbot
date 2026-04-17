"""JWT token creation and verification."""

import jwt
from datetime import datetime, timedelta, timezone
from passlib.context import CryptContext

from app.config import settings

# Use pbkdf2_sha256 to avoid bcrypt backend issues on some platforms.
pwd_context = CryptContext(schemes=["pbkdf2_sha256"], deprecated="auto")


def hash_password(password: str) -> str:
    """Hash a password for storage."""
    return pwd_context.hash(password)


def verify_password(plain: str, hashed: str) -> bool:
    """Verify a password against its hash."""
    return pwd_context.verify(plain, hashed)


def create_token(subject: str) -> str:
    """Create a JWT for the given user ID (subject)."""
    expire = datetime.now(timezone.utc) + timedelta(minutes=settings.JWT_EXPIRE_MINUTES)
    payload = {"sub": subject, "exp": expire}
    return jwt.encode(
        payload,
        settings.JWT_SECRET,
        algorithm=settings.JWT_ALGORITHM,
    )


def verify_token(token: str) -> str:
    """
    Verify JWT and return subject (user_id).
    Raises jwt.ExpiredSignatureError or jwt.InvalidTokenError on failure.
    """
    payload = jwt.decode(
        token,
        settings.JWT_SECRET,
        algorithms=[settings.JWT_ALGORITHM],
    )
    user_id = payload.get("sub")
    if not user_id:
        raise jwt.InvalidTokenError("Missing subject claim")
    return str(user_id)
