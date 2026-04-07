"""
Tests for GET /tasks pagination and the full task CRUD surface.
"""

import pytest
from httpx import AsyncClient

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

_REGISTER_URL = "/api/v1/auth/register"
_LOGIN_URL = "/api/v1/auth/login"
_TASKS_URL = "/api/v1/tasks"


async def _register_and_login(client: AsyncClient, email: str, password: str = "secret123") -> str:
    """Register a user and return a valid Bearer token."""
    await client.post(_REGISTER_URL, json={"email": email, "password": password})
    resp = await client.post(_LOGIN_URL, data={"username": email, "password": password})
    return resp.json()["access_token"]


def _auth(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


async def _create_task(client: AsyncClient, token: str, title: str = "My task") -> dict:
    resp = await client.post(
        _TASKS_URL, json={"title": title}, headers=_auth(token)
    )
    assert resp.status_code == 201
    return resp.json()


# ---------------------------------------------------------------------------
# Pagination — structure & defaults
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_list_tasks_empty(client: AsyncClient) -> None:
    """An authenticated user with no tasks gets an empty paginated response."""
    token = await _register_and_login(client, "tasks_empty@example.com")
    resp = await client.get(_TASKS_URL, headers=_auth(token))

    assert resp.status_code == 200
    body = resp.json()
    assert body["total_count"] == 0
    assert body["page"] == 1
    assert body["page_size"] == 20
    assert body["items"] == []


@pytest.mark.asyncio
async def test_list_tasks_default_pagination(client: AsyncClient) -> None:
    """Default page/page_size values are applied when params are omitted."""
    token = await _register_and_login(client, "tasks_defaults@example.com")

    for i in range(5):
        await _create_task(client, token, title=f"Task {i}")

    resp = await client.get(_TASKS_URL, headers=_auth(token))
    assert resp.status_code == 200
    body = resp.json()
    assert body["total_count"] == 5
    assert body["page"] == 1
    assert body["page_size"] == 20
    assert len(body["items"]) == 5


@pytest.mark.asyncio
async def test_list_tasks_pagination_page_size(client: AsyncClient) -> None:
    """page_size limits the number of items returned."""
    token = await _register_and_login(client, "tasks_pagesize@example.com")

    for i in range(10):
        await _create_task(client, token, title=f"Task {i}")

    resp = await client.get(_TASKS_URL, params={"page_size": 3}, headers=_auth(token))
    assert resp.status_code == 200
    body = resp.json()
    assert body["total_count"] == 10
    assert body["page"] == 1
    assert body["page_size"] == 3
    assert len(body["items"]) == 3


@pytest.mark.asyncio
async def test_list_tasks_pagination_second_page(client: AsyncClient) -> None:
    """Requesting page 2 returns the correct slice of results."""
    token = await _register_and_login(client, "tasks_page2@example.com")

    for i in range(7):
        await _create_task(client, token, title=f"Task {i}")

    # Page 1: items 1-5
    resp1 = await client.get(_TASKS_URL, params={"page": 1, "page_size": 5}, headers=_auth(token))
    body1 = resp1.json()
    assert len(body1["items"]) == 5
    assert body1["total_count"] == 7

    # Page 2: items 6-7
    resp2 = await client.get(_TASKS_URL, params={"page": 2, "page_size": 5}, headers=_auth(token))
    body2 = resp2.json()
    assert body2["page"] == 2
    assert body2["page_size"] == 5
    assert body2["total_count"] == 7
    assert len(body2["items"]) == 2

    # Items across pages must not overlap
    ids_p1 = {item["id"] for item in body1["items"]}
    ids_p2 = {item["id"] for item in body2["items"]}
    assert ids_p1.isdisjoint(ids_p2)


@pytest.mark.asyncio
async def test_list_tasks_page_beyond_range(client: AsyncClient) -> None:
    """Requesting a page beyond the last page returns an empty items list."""
    token = await _register_and_login(client, "tasks_beyond@example.com")
    await _create_task(client, token)

    resp = await client.get(_TASKS_URL, params={"page": 999}, headers=_auth(token))
    assert resp.status_code == 200
    body = resp.json()
    assert body["total_count"] == 1
    assert body["items"] == []


@pytest.mark.asyncio
async def test_list_tasks_page_size_max(client: AsyncClient) -> None:
    """page_size=100 (the maximum) is accepted."""
    token = await _register_and_login(client, "tasks_maxsize@example.com")
    resp = await client.get(
        _TASKS_URL, params={"page": 1, "page_size": 100}, headers=_auth(token)
    )
    assert resp.status_code == 200
    assert resp.json()["page_size"] == 100


# ---------------------------------------------------------------------------
# Pagination — input validation (422 responses)
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_list_tasks_invalid_page_zero(client: AsyncClient) -> None:
    """page=0 must be rejected with 422."""
    token = await _register_and_login(client, "tasks_invalid_page@example.com")
    resp = await client.get(_TASKS_URL, params={"page": 0}, headers=_auth(token))
    assert resp.status_code == 422


@pytest.mark.asyncio
async def test_list_tasks_invalid_page_negative(client: AsyncClient) -> None:
    """Negative page values must be rejected with 422."""
    token = await _register_and_login(client, "tasks_neg_page@example.com")
    resp = await client.get(_TASKS_URL, params={"page": -1}, headers=_auth(token))
    assert resp.status_code == 422


@pytest.mark.asyncio
async def test_list_tasks_invalid_page_size_zero(client: AsyncClient) -> None:
    """page_size=0 must be rejected with 422."""
    token = await _register_and_login(client, "tasks_ps_zero@example.com")
    resp = await client.get(_TASKS_URL, params={"page_size": 0}, headers=_auth(token))
    assert resp.status_code == 422


@pytest.mark.asyncio
async def test_list_tasks_invalid_page_size_exceeds_max(client: AsyncClient) -> None:
    """page_size > 100 must be rejected with 422."""
    token = await _register_and_login(client, "tasks_ps_over@example.com")
    resp = await client.get(_TASKS_URL, params={"page_size": 101}, headers=_auth(token))
    assert resp.status_code == 422


@pytest.mark.asyncio
async def test_list_tasks_invalid_non_integer_page(client: AsyncClient) -> None:
    """Non-integer page parameter must be rejected with 422."""
    token = await _register_and_login(client, "tasks_nonint@example.com")
    resp = await client.get(_TASKS_URL, params={"page": "abc"}, headers=_auth(token))
    assert resp.status_code == 422


# ---------------------------------------------------------------------------
# Authentication
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_list_tasks_unauthenticated(client: AsyncClient) -> None:
    """Requests without a token must be rejected with 401."""
    resp = await client.get(_TASKS_URL)
    assert resp.status_code == 401


# ---------------------------------------------------------------------------
# Isolation — tasks scoped to owner
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_list_tasks_isolation(client: AsyncClient) -> None:
    """Users can only see their own tasks."""
    token_a = await _register_and_login(client, "tasks_iso_a@example.com")
    token_b = await _register_and_login(client, "tasks_iso_b@example.com")

    await _create_task(client, token_a, title="A's task")
    await _create_task(client, token_b, title="B's task")

    resp_a = await client.get(_TASKS_URL, headers=_auth(token_a))
    resp_b = await client.get(_TASKS_URL, headers=_auth(token_b))

    assert resp_a.json()["total_count"] == 1
    assert resp_b.json()["total_count"] == 1
    assert resp_a.json()["items"][0]["title"] == "A's task"
    assert resp_b.json()["items"][0]["title"] == "B's task"


# ---------------------------------------------------------------------------
# Response shape
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_list_tasks_item_schema(client: AsyncClient) -> None:
    """Each item in the response contains the expected fields."""
    token = await _register_and_login(client, "tasks_schema@example.com")
    await _create_task(client, token, title="Schema check")

    resp = await client.get(_TASKS_URL, headers=_auth(token))
    assert resp.status_code == 200
    item = resp.json()["items"][0]

    for field in ("id", "title", "description", "is_completed", "owner_id", "created_at", "updated_at"):
        assert field in item, f"Missing field: {field}"


# ---------------------------------------------------------------------------
# CRUD smoke tests (create / get / update / delete)
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_create_task(client: AsyncClient) -> None:
    token = await _register_and_login(client, "tasks_create@example.com")
    resp = await client.post(
        _TASKS_URL,
        json={"title": "New task", "description": "Details here"},
        headers=_auth(token),
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["title"] == "New task"
    assert data["description"] == "Details here"
    assert data["is_completed"] is False


@pytest.mark.asyncio
async def test_get_task(client: AsyncClient) -> None:
    token = await _register_and_login(client, "tasks_get@example.com")
    created = await _create_task(client, token, "Fetch me")

    resp = await client.get(f"{_TASKS_URL}/{created['id']}", headers=_auth(token))
    assert resp.status_code == 200
    assert resp.json()["id"] == created["id"]


@pytest.mark.asyncio
async def test_get_task_not_found(client: AsyncClient) -> None:
    token = await _register_and_login(client, "tasks_404@example.com")
    resp = await client.get(f"{_TASKS_URL}/99999", headers=_auth(token))
    assert resp.status_code == 404


@pytest.mark.asyncio
async def test_update_task(client: AsyncClient) -> None:
    token = await _register_and_login(client, "tasks_update@example.com")
    created = await _create_task(client, token, "Original")

    resp = await client.patch(
        f"{_TASKS_URL}/{created['id']}",
        json={"title": "Updated", "is_completed": True},
        headers=_auth(token),
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["title"] == "Updated"
    assert data["is_completed"] is True


@pytest.mark.asyncio
async def test_delete_task(client: AsyncClient) -> None:
    token = await _register_and_login(client, "tasks_delete@example.com")
    created = await _create_task(client, token, "Delete me")

    del_resp = await client.delete(f"{_TASKS_URL}/{created['id']}", headers=_auth(token))
    assert del_resp.status_code == 204

    get_resp = await client.get(f"{_TASKS_URL}/{created['id']}", headers=_auth(token))
    assert get_resp.status_code == 404


@pytest.mark.asyncio
async def test_deleted_task_excluded_from_list(client: AsyncClient) -> None:
    """Deleting a task removes it from the paginated list."""
    token = await _register_and_login(client, "tasks_del_list@example.com")
    t1 = await _create_task(client, token, "Keep")
    t2 = await _create_task(client, token, "Remove")

    await client.delete(f"{_TASKS_URL}/{t2['id']}", headers=_auth(token))

    resp = await client.get(_TASKS_URL, headers=_auth(token))
    body = resp.json()
    assert body["total_count"] == 1
    assert body["items"][0]["id"] == t1["id"]
