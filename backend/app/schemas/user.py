from pydantic import BaseModel, EmailStr, ConfigDict
from datetime import datetime


# ── Shared ────────────────────────────────────────────────────────────────────
class UserBase(BaseModel):
    email: EmailStr
    full_name: str | None = None
    is_active: bool = True


# ── Request schemas ───────────────────────────────────────────────────────────
class UserCreate(UserBase):
    password: str


class UserUpdate(BaseModel):
    full_name: str | None = None
    password: str | None = None


# ── Response schemas ──────────────────────────────────────────────────────────
class UserResponse(UserBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    is_superuser: bool
    created_at: datetime
    updated_at: datetime


class UserProfile(BaseModel):
    """Full profile payload returned by GET /users/me."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    email: EmailStr
    full_name: str | None = None
    is_active: bool
    is_superuser: bool
    created_at: datetime
    updated_at: datetime


# ── Envelope wrappers ─────────────────────────────────────────────────────────
class UserProfileResponse(BaseModel):
    """Enveloped response: { data, error, status }."""

    data: UserProfile
    error: str | None = None
    status: int = 200
