"""
Admin router
"""
from fastapi import APIRouter, HTTPException, status, Depends
from app.schemas import User, Stats
from app.dependencies import get_current_user, require_admin, get_storage
from app.storage import Storage
from collections import Counter

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/stats", response_model=Stats)
async def get_stats(
    current_user: User = Depends(require_admin),
    storage: Storage = Depends(get_storage)
) -> Stats:
    """Get statistics for all tasks"""
    all_tasks = storage.get_all_tasks()

    status_counts = Counter(task["status"] for task in all_tasks)

    return Stats(
        total_tasks=len(all_tasks),
        by_status={
            "todo": status_counts.get("todo", 0),
            "in_progress": status_counts.get("in_progress", 0),
            "done": status_counts.get("done", 0)
        }
    )


@router.delete("/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_task_admin(
    task_id: int,
    current_user: User = Depends(require_admin),
    storage: Storage = Depends(get_storage)
):
    """Delete any task (admin only)"""
    task = storage.get_task(task_id)
    if not task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")

    storage.delete_task(task_id)
    return None

