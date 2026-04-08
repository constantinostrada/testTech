"""
Task service — business logic and database access layer for task operations.
"""

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.task import Task
from app.schemas.task import TaskCreate, TaskUpdate


class TaskService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def get_by_id(self, task_id: int, owner_id: int) -> Task | None:
        result = await self.db.execute(
            select(Task).where(Task.id == task_id, Task.owner_id == owner_id)
        )
        return result.scalar_one_or_none()

    async def list_for_owner(
        self,
        owner_id: int,
        limit: int,
        offset: int,
    ) -> tuple[list[Task], int]:
        """Return a page of tasks and the total count for the given owner."""
        base_query = select(Task).where(Task.owner_id == owner_id)

        total_result = await self.db.execute(
            select(func.count()).select_from(base_query.subquery())
        )
        total = total_result.scalar_one()

        items_result = await self.db.execute(
            base_query.order_by(Task.created_at.desc()).offset(offset).limit(limit)
        )
        items = list(items_result.scalars().all())

        return items, total

    async def create(self, data: TaskCreate, owner_id: int) -> Task:
        task = Task(
            title=data.title,
            description=data.description,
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
