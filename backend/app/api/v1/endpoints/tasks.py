"""
Task endpoints — CRUD for the authenticated user's tasks.

Pagination:
  GET /tasks?page=1&page_size=20
  - page      : 1-based page number (default 1, must be ≥ 1)
  - page_size : items per page     (default 20, range 1–100)
"""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.dependencies import get_current_active_user
from app.models.user import User
from app.schemas.task import PaginatedResponse, TaskCreate, TaskResponse, TaskUpdate
from app.services.task import TaskService

router = APIRouter()

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

_PAGE_SIZE_DEFAULT = 20
_PAGE_SIZE_MAX = 100


# ---------------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------------


@router.get(
    "",
    response_model=PaginatedResponse[TaskResponse],
    summary="List tasks (paginated)",
    status_code=status.HTTP_200_OK,
)
async def list_tasks(
    current_user: Annotated[User, Depends(get_current_active_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
    page: Annotated[
        int,
        Query(ge=1, description="Page number (1-based)."),
    ] = 1,
    page_size: Annotated[
        int,
        Query(ge=1, le=_PAGE_SIZE_MAX, description=f"Items per page (max {_PAGE_SIZE_MAX})."),
    ] = _PAGE_SIZE_DEFAULT,
) -> PaginatedResponse[TaskResponse]:
    """
    Return a paginated list of tasks owned by the authenticated user.

    Results are ordered by **created_at descending** (newest first).
    """
    task_service = TaskService(db)
    total_count, tasks = await task_service.list_for_owner(
        current_user.id, page=page, page_size=page_size
    )
    return PaginatedResponse[TaskResponse](
        total_count=total_count,
        page=page,
        page_size=page_size,
        items=[TaskResponse.model_validate(t) for t in tasks],
    )


@router.post(
    "",
    response_model=TaskResponse,
    summary="Create a task",
    status_code=status.HTTP_201_CREATED,
)
async def create_task(
    data: TaskCreate,
    current_user: Annotated[User, Depends(get_current_active_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> TaskResponse:
    task_service = TaskService(db)
    task = await task_service.create(current_user.id, data)
    return TaskResponse.model_validate(task)


@router.get(
    "/{task_id}",
    response_model=TaskResponse,
    summary="Get a task by ID",
    status_code=status.HTTP_200_OK,
)
async def get_task(
    task_id: int,
    current_user: Annotated[User, Depends(get_current_active_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> TaskResponse:
    task_service = TaskService(db)
    task = await task_service.get_by_id(task_id, current_user.id)
    if not task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    return TaskResponse.model_validate(task)


@router.patch(
    "/{task_id}",
    response_model=TaskResponse,
    summary="Update a task",
    status_code=status.HTTP_200_OK,
)
async def update_task(
    task_id: int,
    data: TaskUpdate,
    current_user: Annotated[User, Depends(get_current_active_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> TaskResponse:
    task_service = TaskService(db)
    task = await task_service.get_by_id(task_id, current_user.id)
    if not task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    updated = await task_service.update(task, data)
    return TaskResponse.model_validate(updated)


@router.delete(
    "/{task_id}",
    summary="Delete a task",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def delete_task(
    task_id: int,
    current_user: Annotated[User, Depends(get_current_active_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> None:
    task_service = TaskService(db)
    task = await task_service.get_by_id(task_id, current_user.id)
    if not task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    await task_service.delete(task)
