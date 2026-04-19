from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy.orm import Session

from app import crud, models, schemas
from app.database import get_db


router = APIRouter(prefix="/tasks", tags=["tasks"])

DbSession = Annotated[Session, Depends(get_db)]


@router.post("", response_model=schemas.TaskRead, status_code=status.HTTP_201_CREATED)
def create_task(task_in: schemas.TaskCreate, db: DbSession) -> models.Task:
    return crud.create_task(db, task_in)


@router.get("", response_model=schemas.TaskList)
def get_tasks(
    db: DbSession,
    status: models.TaskStatus | None = None,
    priority: models.TaskPriority | None = None,
    search: Annotated[str | None, Query(min_length=1, max_length=120)] = None,
    sort_by: Annotated[crud.TaskSortField, Query()] = "created_at",
    order: Annotated[crud.SortOrder, Query()] = "desc",
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> schemas.TaskList:
    total, tasks = crud.list_tasks(
        db,
        status=status,
        priority=priority,
        search=search,
        sort_by=sort_by,
        order=order,
        limit=limit,
        offset=offset,
    )
    return schemas.TaskList(total=total, items=tasks)


@router.get("/{task_id}", response_model=schemas.TaskRead)
def get_task(task_id: int, db: DbSession) -> models.Task:
    task = crud.get_task(db, task_id)
    if task is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    return task


@router.patch("/{task_id}", response_model=schemas.TaskRead)
def update_task(
    task_id: int,
    task_in: schemas.TaskUpdate,
    db: DbSession,
) -> models.Task:
    task = crud.get_task(db, task_id)
    if task is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    return crud.update_task(db, task, task_in)


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(task_id: int, db: DbSession) -> Response:
    task = crud.get_task(db, task_id)
    if task is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")

    crud.delete_task(db, task)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
