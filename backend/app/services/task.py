"""
Task service — business logic and database access for task operations.
"""

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.task import Task
from app.schemas.task import TaskCreate, TaskUpdate


class TaskService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def get_by_id(self, task_id: int, owner_id: int) -> Task | None:
        """Return a single task belonging to *owner_id*, or None."""
        result = await self.db.execute(
            select(Task).where(Task.id == task_id, Task.owner_id == owner_id)
        )
        return result.scalar_one_or_none()

    async def list_for_owner(
        self, owner_id: int, *, page: int, page_size: int
    ) -> tuple[int, list[Task]]:
        """
        Return a (total_count, items) tuple for *owner_id*.

        Rows are ordered by created_at descending (newest first) then by id
        descending as a stable tie-breaker, so the result is deterministic.
        """
        base_query = select(Task).where(Task.owner_id == owner_id)

        # Total count — executed as a scalar sub-query to avoid loading rows
        count_result = await self.db.execute(
            select(func.count()).select_from(base_query.subquery())
        )
        total_count: int = count_result.scalar_one()

        # Paginated slice
        offset = (page - 1) * page_size
        items_result = await self.db.execute(
            base_query.order_by(Task.created_at.desc(), Task.id.desc())
            .offset(offset)
            .limit(page_size)
        )
        items: list[Task] = list(items_result.scalars().all())

        return total_count, items

    async def create(self, owner_id: int, data: TaskCreate) -> Task:
        task = Task(
            title=data.title,
            description=data.description,
            is_completed=data.is_completed,
            owner_id=owner_id,
        )
        self.db.add(task)
        await self.db.flush()
        await self.db.refresh(task)
        return task

    async def update(self, task: Task, data: TaskUpdate) -> Task:
        if data.title is not None:
            task.title = data.title
        if data.description is not None:
            task.description = data.description
        if data.is_completed is not None:
            task.is_completed = data.is_completed
        await self.db.flush()
        await self.db.refresh(task)
        return task

    async def delete(self, task: Task) -> None:
        await self.db.delete(task)
        await self.db.flush()
