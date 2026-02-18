from fastapi import APIRouter, HTTPException, Depends, status, Query
from typing import List, Optional
import schemas
from crud import TaskRepository
from database import database

router = APIRouter(
    prefix="/tasks",
    tags=["tasks"],
)

async def get_repository():
    return TaskRepository(database)

@router.get("/", response_model=List[schemas.TaskResponse])
async def get_tasks(
    completed: Optional[bool] = Query(None, description="Фильтр по статусу выполнения"),
    skip: int = Query(0, ge=0, description="Сколько записей пропустить"),
    limit: int = Query(10, ge=1, le=100, description="Сколько записей вернуть"),
    repo: TaskRepository = Depends(get_repository)
):
    """
    Получить все задачи с фильтрацией и пагинацией
    
    Параметры:
    - completed: true - только выполненные, false - только невыполненные
    - skip: сколько записей пропустить (для пагинации)
    - limit: сколько записей вернуть (макс 100)
    """
    tasks = await repo.get_all(completed=completed, skip=skip, limit=limit)
    return tasks

@router.get("/{task_id}", response_model=schemas.TaskResponse)
async def get_task(
    task_id: int,
    repo: TaskRepository = Depends(get_repository)
):
    """Получить задачу по ID"""
    task = await repo.get_by_id(task_id)
    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task with id {task_id} not found"
        )
    return task

@router.post("/", response_model=schemas.TaskResponse, status_code=status.HTTP_201_CREATED)
async def create_task(
    task: schemas.TaskCreate,
    repo: TaskRepository = Depends(get_repository)
):
    """Создать новую задачу (можно указать категории)"""
    task_id = await repo.create(task)
    created_task = await repo.get_by_id(task_id)
    return created_task

@router.put("/{task_id}", response_model=schemas.TaskResponse)
async def update_task(
    task_id: int,
    task: schemas.TaskUpdate,
    repo: TaskRepository = Depends(get_repository)
):
    """Обновить задачу (можно обновить категории)"""
    existing = await repo.get_by_id(task_id)
    if not existing:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task with id {task_id} not found"
        )
    
    await repo.update(task_id, task)
    updated_task = await repo.get_by_id(task_id)
    return updated_task

@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_task(
    task_id: int,
    repo: TaskRepository = Depends(get_repository)
):
    """Удалить задачу"""
    deleted = await repo.delete(task_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task with id {task_id} not found"
        )