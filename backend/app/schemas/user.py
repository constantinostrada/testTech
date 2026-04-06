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
