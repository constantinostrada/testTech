from pydantic import BaseModel


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class TokenPayload(BaseModel):
    """
    Claims expected inside every access token.

    ``sub`` is the user ID (stored as a string per the JWT spec).
    It is required — tokens without a subject are rejected during validation.
    """

    sub: str
