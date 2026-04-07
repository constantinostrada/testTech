"""
Tests for GET /users/me — user profile endpoint.

Covers:
- Authenticated request returns full profile envelope
- Unauthenticated request (no token) returns 401
- Request with a malformed/invalid token returns 401
- Request with an expired/tampered token returns 401
- Profile payload contains all expected fields with correct types
"""

import pytest
from httpx import AsyncClient

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

_REGISTER_URL = "/api/v1/auth/register"
_LOGIN_URL = "/api/v1/auth/login"
_ME_URL = "/api/v1/users/me"


async def _register_and_login(client: AsyncClient, email: str, password: str = "secret123") -> str:
    """Register a user and return an access token."""
    await client.post(
        _REGISTER_URL,
        json={"email": email, "password": password, "full_name": "Test User"},
    )
    response = await client.post(
        _LOGIN_URL,
        data={"username": email, "password": password},
    )
    assert response.status_code == 200, f"Login failed: {response.text}"
    return response.json()["access_token"]


# ---------------------------------------------------------------------------
# Authenticated cases
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_get_me_returns_profile_envelope(client: AsyncClient) -> None:
    """Authenticated request receives a { data, error, status } envelope."""
    token = await _register_and_login(client, "me_test@example.com")

    response = await client.get(_ME_URL, headers={"Authorization": f"Bearer {token}"})

    assert response.status_code == 200
    body = response.json()

    # Envelope shape
    assert "data" in body
    assert "error" in body
    assert "status" in body
    assert body["status"] == 200
    assert body["error"] is None


@pytest.mark.asyncio
async def test_get_me_profile_fields(client: AsyncClient) -> None:
    """Profile data contains all expected fields with correct values."""
    email = "profile_fields@example.com"
    token = await _register_and_login(client, email)

    response = await client.get(_ME_URL, headers={"Authorization": f"Bearer {token}"})

    assert response.status_code == 200
    profile = response.json()["data"]

    assert profile["email"] == email
    assert profile["full_name"] == "Test User"
    assert profile["is_active"] is True
    assert profile["is_superuser"] is False
    assert "id" in profile
    assert isinstance(profile["id"], int)
    assert "created_at" in profile
    assert "updated_at" in profile


@pytest.mark.asyncio
async def test_get_me_does_not_expose_password(client: AsyncClient) -> None:
    """Hashed password must never appear in the profile response."""
    token = await _register_and_login(client, "no_password_leak@example.com")

    response = await client.get(_ME_URL, headers={"Authorization": f"Bearer {token}"})

    assert response.status_code == 200
    body = response.json()
    # Check both top-level and nested data object
    assert "password" not in body
    assert "hashed_password" not in body
    assert "password" not in body.get("data", {})
    assert "hashed_password" not in body.get("data", {})


# ---------------------------------------------------------------------------
# Unauthenticated / invalid-token cases
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_get_me_without_token_returns_401(client: AsyncClient) -> None:
    """Request without Authorization header is rejected with 401."""
    response = await client.get(_ME_URL)

    assert response.status_code == 401


@pytest.mark.asyncio
async def test_get_me_with_malformed_token_returns_401(client: AsyncClient) -> None:
    """A syntactically invalid Bearer token is rejected with 401."""
    response = await client.get(
        _ME_URL,
        headers={"Authorization": "Bearer this.is.not.a.valid.jwt"},
    )

    assert response.status_code == 401


@pytest.mark.asyncio
async def test_get_me_with_wrong_scheme_returns_401(client: AsyncClient) -> None:
    """Non-Bearer auth schemes (e.g. Basic) are rejected with 401."""
    response = await client.get(
        _ME_URL,
        headers={"Authorization": "Basic dXNlcjpwYXNz"},
    )

    assert response.status_code == 401


@pytest.mark.asyncio
async def test_get_me_with_tampered_token_returns_401(client: AsyncClient) -> None:
    """A JWT with a corrupted signature is rejected with 401."""
    token = await _register_and_login(client, "tampered_token@example.com")
    # Flip the last character of the signature segment to corrupt it
    tampered = token[:-1] + ("A" if token[-1] != "A" else "B")

    response = await client.get(
        _ME_URL,
        headers={"Authorization": f"Bearer {tampered}"},
    )

    assert response.status_code == 401


@pytest.mark.asyncio
async def test_get_me_with_empty_bearer_returns_401(client: AsyncClient) -> None:
    """An empty Bearer value is rejected with 401."""
    response = await client.get(
        _ME_URL,
        headers={"Authorization": "Bearer "},
    )

    assert response.status_code == 401
