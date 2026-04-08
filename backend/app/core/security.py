"""
JWT token creation/verification and password hashing.
"""

from datetime import datetime, timedelta, timezone
from typing import Any

import bcrypt
from jose import JWTError, jwt

from app.core.config import settings
from app.schemas.token import TokenPayload


# =============================================================================
# Password utilities
# =============================================================================

def hash_password(plain_password: str) -> str:
    """Return a bcrypt hash of *plain_password*."""
    return bcrypt.hashpw(plain_password.encode(), bcrypt.gensalt()).decode()


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Return ``True`` if *plain_password* matches the stored *hashed_password*."""
    return bcrypt.checkpw(plain_password.encode(), hashed_password.encode())


# =============================================================================
# JWT utilities
# =============================================================================

def create_access_token(subject: str | Any, expires_delta: timedelta | None = None) -> str:
    """Encode a signed JWT access token with ``sub``, ``iat``, and ``exp`` claims."""
    now = datetime.now(timezone.utc)
    expire = now + (expires_delta or timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES))
    payload: dict[str, Any] = {"sub": str(subject), "iat": now, "exp": expire}
    return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


def decode_access_token(token: str) -> TokenPayload:
    """
    Decode and validate a JWT access token.

    Returns a :class:`~app.schemas.token.TokenPayload` on success.

    Raises:
        jose.JWTError: If the token is expired, tampered with, or structurally invalid.
        ValueError: If the ``sub`` claim is missing or blank.
    """
    raw: dict[str, Any] = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])

    sub: str | None = raw.get("sub")
    if not sub:
        raise ValueError("Token is missing required 'sub' claim")

    return TokenPayload(sub=sub)
