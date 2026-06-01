"""
Tasks router
"""
from fastapi import APIRouter, HTTPException, status, Depends
from typing import Optional
from app.schemas import Task, TaskCreate, TaskUpdate, User
from app.storage import Storage
from app.dependencies import get_current_user, get_storage

router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.post("", status_code=status.HTTP_201_CREATED, response_model=Task)
async def create_task(
    task_data: TaskCreate,
    current_user: User = Depends(get_current_user),
    storage: Storage = Depends(get_storage)
) -> Task:
    """Create a new task"""
    task = storage.create_task({
        "title": task_data.title,
        "description": task_data.description,
        "status": task_data.status,
        "priority": task_data.priority,
        "owner_id": current_user.id
    })
    return Task(**task)


@router.get("", response_model=list[Task])
async def get_tasks(
    status_filter: Optional[str] = None,
    status: Optional[str] = None,
    min_priority: Optional[int] = None,
    current_user: User = Depends(get_current_user),
    storage: Storage = Depends(get_storage)
) -> list[Task]:
    """Get all tasks for current user with optional filters"""
    # Support both parameter names for backwards compatibility
    filter_status = status_filter or status

    tasks = storage.get_user_tasks(
        current_user.id,
        status=filter_status,
        min_priority=min_priority
    )
    return [Task(**task) for task in tasks]


@router.get("/{task_id}", response_model=Task)
async def get_task(
    task_id: int,
    current_user: User = Depends(get_current_user),
    storage: Storage = Depends(get_storage)
) -> Task:
    """Get a specific task"""
    task = storage.get_task(task_id)
    if not task or task["owner_id"] != current_user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    return Task(**task)


@router.patch("/{task_id}/status", response_model=Task)
async def update_task_status(
    task_id: int,
    status_update: TaskUpdate,
    current_user: User = Depends(get_current_user),
    storage: Storage = Depends(get_storage)
) -> Task:
    """Update task status"""
    task = storage.get_task(task_id)
    if not task or task["owner_id"] != current_user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")

    updated_task = storage.update_task_status(task_id, status_update.status)
    return Task(**updated_task)


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_task(
    task_id: int,
    current_user: User = Depends(get_current_user),
    storage: Storage = Depends(get_storage)
):
    """Delete a task"""
    task = storage.get_task(task_id)
    if not task or task["owner_id"] != current_user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")

    storage.delete_task(task_id)
    return None


