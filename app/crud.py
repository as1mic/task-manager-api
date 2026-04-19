from typing import Literal

from sqlalchemy import Select, func, select
from sqlalchemy.orm import Session

from app import models, schemas


TaskSortField = Literal["created_at", "updated_at", "title", "status", "priority"]
SortOrder = Literal["asc", "desc"]

SORT_COLUMNS = {
    "created_at": models.Task.created_at,
    "updated_at": models.Task.updated_at,
    "title": models.Task.title,
    "status": models.Task.status,
    "priority": models.Task.priority,
}


def create_task(db: Session, task_in: schemas.TaskCreate) -> models.Task:
    task = models.Task(**task_in.model_dump())
    db.add(task)
    db.commit()
    db.refresh(task)
    return task


def get_task(db: Session, task_id: int) -> models.Task | None:
    return db.get(models.Task, task_id)


def list_tasks(
    db: Session,
    *,
    status: models.TaskStatus | None = None,
    priority: models.TaskPriority | None = None,
    search: str | None = None,
    sort_by: TaskSortField = "created_at",
    order: SortOrder = "desc",
    limit: int = 50,
    offset: int = 0,
) -> tuple[int, list[models.Task]]:
    query = _apply_task_filters(
        select(models.Task),
        status=status,
        priority=priority,
        search=search,
    )
    total_query = _apply_task_filters(
        select(func.count()).select_from(models.Task),
        status=status,
        priority=priority,
        search=search,
    )

    sort_column = SORT_COLUMNS[sort_by]
    query = query.order_by(sort_column.asc() if order == "asc" else sort_column.desc())
    query = query.offset(offset).limit(limit)

    total = db.scalar(total_query) or 0
    tasks = list(db.scalars(query).all())
    return total, tasks


def update_task(
    db: Session,
    task: models.Task,
    task_in: schemas.TaskUpdate,
) -> models.Task:
    updates = task_in.model_dump(exclude_unset=True)
    for field, value in updates.items():
        setattr(task, field, value)

    db.add(task)
    db.commit()
    db.refresh(task)
    return task


def delete_task(db: Session, task: models.Task) -> None:
    db.delete(task)
    db.commit()


def _apply_task_filters(
    query: Select[tuple[models.Task]] | Select[tuple[int]],
    *,
    status: models.TaskStatus | None,
    priority: models.TaskPriority | None,
    search: str | None,
) -> Select[tuple[models.Task]] | Select[tuple[int]]:
    if status is not None:
        query = query.where(models.Task.status == status)
    if priority is not None:
        query = query.where(models.Task.priority == priority)
    if search:
        query = query.where(models.Task.title.ilike(f"%{search}%"))
    return query
