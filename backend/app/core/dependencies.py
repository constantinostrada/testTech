"""
FastAPI reusable dependencies (auth guard, pagination, etc.)
"""

from typing import Annotated

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import decode_access_token
from app.models.user import User
from app.services.user import UserService

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")

# Shared 401 response used for every authentication failure.
# A single, generic message is intentional — it avoids leaking whether the
# user ID exists, the token has expired, or the signature is wrong.
_CREDENTIALS_EXCEPTION = HTTPException(
    status_code=status.HTTP_401_UNAUTHORIZED,
    detail="Could not validate credentials",
    headers={"WWW-Authenticate": "Bearer"},
)


async def get_current_user(
    token: Annotated[str, Depends(oauth2_scheme)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> User:
    """
    Validate the Bearer token and return the corresponding :class:`~app.models.user.User`.

    Raises ``401 Unauthorized`` when:
    - The token signature is invalid or it has expired.
    - The ``sub`` claim is missing or is not a valid integer user ID.
    - No user exists for the ID encoded in the token.

    .. note::
        This dependency does **not** enforce ``is_active``.  Use
        :func:`get_current_active_user` for endpoints that must reject
        deactivated accounts.
    """
    try:
        token_data = decode_access_token(token)
    except (JWTError, ValueError):
        raise _CREDENTIALS_EXCEPTION

    try:
        user_id = int(token_data.sub)
    except ValueError:
        # ``sub`` is present but is not a numeric user ID.
        raise _CREDENTIALS_EXCEPTION

    user_service = UserService(db)
    user = await user_service.get_by_id(user_id)
    if user is None:
        raise _CREDENTIALS_EXCEPTION

    return user


async def get_current_active_user(
    current_user: Annotated[User, Depends(get_current_user)],
) -> User:
    """
    Extend :func:`get_current_user` by enforcing that the account is active.

    Raises ``403 Forbidden`` for deactivated accounts so callers can
    distinguish "bad token" (401) from "valid token, disabled account" (403).
    """
    if not current_user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is deactivated",
        )
    return current_user
