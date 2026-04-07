"""
User endpoints.
"""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.dependencies import get_current_active_user
from app.models.user import User
from app.schemas.user import UserProfile, UserProfileResponse, UserResponse, UserUpdate
from app.services.user import UserService

router = APIRouter()


@router.get(
    "/me",
    response_model=UserProfileResponse,
    status_code=status.HTTP_200_OK,
    summary="Get current user profile",
    responses={
        status.HTTP_401_UNAUTHORIZED: {"description": "Missing or invalid authentication token"},
    },
)
async def read_current_user(
    current_user: Annotated[User, Depends(get_current_active_user)],
) -> UserProfileResponse:
    """Return the authenticated user's profile.

    Requires a valid Bearer token in the Authorization header.
    Returns 401 Unauthorized if the token is missing or invalid.
    """
    return UserProfileResponse(
        data=UserProfile.model_validate(current_user),
        status=status.HTTP_200_OK,
    )


@router.patch("/me", response_model=UserResponse, summary="Update current user profile")
async def update_current_user(
    data: UserUpdate,
    current_user: Annotated[User, Depends(get_current_active_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> UserResponse:
    user_service = UserService(db)
    updated = await user_service.update(current_user, data)
    return UserResponse.model_validate(updated)


@router.get("/{user_id}", response_model=UserResponse, summary="Get user by ID (admin)")
async def read_user(
    user_id: int,
    current_user: Annotated[User, Depends(get_current_active_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> UserResponse:
    if not current_user.is_superuser:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not enough privileges")
    user_service = UserService(db)
    user = await user_service.get_by_id(user_id)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return UserResponse.model_validate(user)
