"""
Tests for GET /tasks pagination and basic task CRUD.
"""

import pytest
from httpx import AsyncClient


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

async def _register_and_login(client: AsyncClient, email: str, password: str = "secret123") -> str:
    """Register a user and return a Bearer token."""
    await client.post(
        "/api/v1/auth/register",
        json={"email": email, "password": password, "full_name": "Test User"},
    )
    response = await client.post(
        "/api/v1/auth/login",
        data={"username": email, "password": password},
    )
    return response.json()["access_token"]


async def _create_task(client: AsyncClient, token: str, title: str) -> dict:
    response = await client.post(
        "/api/v1/tasks",
        json={"title": title},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 201
    return response.json()


# ---------------------------------------------------------------------------
# Pagination — response shape
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_list_tasks_empty(client: AsyncClient) -> None:
    """Empty task list returns the correct paginated envelope with zeros."""
    token = await _register_and_login(client, "tasks_empty@example.com")
    response = await client.get(
        "/api/v1/tasks",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["items"] == []
    assert data["total"] == 0
    assert data["limit"] == 20
    assert data["offset"] == 0


@pytest.mark.asyncio
async def test_list_tasks_default_pagination(client: AsyncClient) -> None:
    """Default limit is 20 and offset is 0."""
    token = await _register_and_login(client, "tasks_defaults@example.com")
    for i in range(5):
        await _create_task(client, token, f"Task {i}")

    response = await client.get(
        "/api/v1/tasks",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 5
    assert data["limit"] == 20
    assert data["offset"] == 0
    assert len(data["items"]) == 5


@pytest.mark.asyncio
async def test_list_tasks_limit(client: AsyncClient) -> None:
    """limit query parameter caps the number of returned items."""
    token = await _register_and_login(client, "tasks_limit@example.com")
    for i in range(10):
        await _create_task(client, token, f"Task {i}")

    response = await client.get(
        "/api/v1/tasks?limit=3",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 10
    assert data["limit"] == 3
    assert data["offset"] == 0
    assert len(data["items"]) == 3


@pytest.mark.asyncio
async def test_list_tasks_offset(client: AsyncClient) -> None:
    """offset query parameter skips the expected number of items."""
    token = await _register_and_login(client, "tasks_offset@example.com")
    for i in range(5):
        await _create_task(client, token, f"Task {i}")

    response = await client.get(
        "/api/v1/tasks?offset=3",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 5
    assert data["offset"] == 3
    assert len(data["items"]) == 2


@pytest.mark.asyncio
async def test_list_tasks_limit_and_offset(client: AsyncClient) -> None:
    """limit and offset together produce correct pages."""
    token = await _register_and_login(client, "tasks_page@example.com")
    for i in range(10):
        await _create_task(client, token, f"Task {i}")

    # Page 1
    page1 = await client.get(
        "/api/v1/tasks?limit=4&offset=0",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert page1.status_code == 200
    page1_data = page1.json()
    assert len(page1_data["items"]) == 4
    assert page1_data["total"] == 10

    # Page 2
    page2 = await client.get(
        "/api/v1/tasks?limit=4&offset=4",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert page2.status_code == 200
    page2_data = page2.json()
    assert len(page2_data["items"]) == 4
    assert page2_data["total"] == 10

    # Pages should not overlap
    page1_ids = {item["id"] for item in page1_data["items"]}
    page2_ids = {item["id"] for item in page2_data["items"]}
    assert page1_ids.isdisjoint(page2_ids)


@pytest.mark.asyncio
async def test_list_tasks_offset_beyond_total(client: AsyncClient) -> None:
    """An offset beyond the total returns an empty items list but correct total."""
    token = await _register_and_login(client, "tasks_beyond@example.com")
    for i in range(3):
        await _create_task(client, token, f"Task {i}")

    response = await client.get(
        "/api/v1/tasks?offset=100",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 3
    assert data["items"] == []
    assert data["offset"] == 100


@pytest.mark.asyncio
async def test_list_tasks_max_limit(client: AsyncClient) -> None:
    """limit is capped at 100; requesting 101 returns a 422 validation error."""
    token = await _register_and_login(client, "tasks_maxlimit@example.com")
    response = await client.get(
        "/api/v1/tasks?limit=101",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_list_tasks_invalid_limit(client: AsyncClient) -> None:
    """limit=0 is rejected with 422."""
    token = await _register_and_login(client, "tasks_invalidlimit@example.com")
    response = await client.get(
        "/api/v1/tasks?limit=0",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_list_tasks_negative_offset(client: AsyncClient) -> None:
    """Negative offset is rejected with 422."""
    token = await _register_and_login(client, "tasks_negoffset@example.com")
    response = await client.get(
        "/api/v1/tasks?offset=-1",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 422


# ---------------------------------------------------------------------------
# Isolation — users only see their own tasks
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_list_tasks_user_isolation(client: AsyncClient) -> None:
    """Tasks are scoped to the authenticated user; other users' tasks are hidden."""
    token_a = await _register_and_login(client, "tasks_user_a@example.com")
    token_b = await _register_and_login(client, "tasks_user_b@example.com")

    await _create_task(client, token_a, "User A task 1")
    await _create_task(client, token_a, "User A task 2")
    await _create_task(client, token_b, "User B task 1")

    resp_a = await client.get("/api/v1/tasks", headers={"Authorization": f"Bearer {token_a}"})
    resp_b = await client.get("/api/v1/tasks", headers={"Authorization": f"Bearer {token_b}"})

    assert resp_a.json()["total"] == 2
    assert resp_b.json()["total"] == 1


# ---------------------------------------------------------------------------
# Auth guard
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_list_tasks_requires_auth(client: AsyncClient) -> None:
    """GET /tasks without a token returns 401."""
    response = await client.get("/api/v1/tasks")
    assert response.status_code == 401


# ---------------------------------------------------------------------------
# Response item shape
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_task_response_fields(client: AsyncClient) -> None:
    """Each item in the list contains the expected fields."""
    token = await _register_and_login(client, "tasks_fields@example.com")
    await _create_task(client, token, "Field check task")

    response = await client.get("/api/v1/tasks", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
    item = response.json()["items"][0]

    for field in ("id", "title", "description", "is_completed", "owner_id", "created_at", "updated_at"):
        assert field in item, f"Missing field: {field}"

    assert item["title"] == "Field check task"
    assert item["is_completed"] is False
