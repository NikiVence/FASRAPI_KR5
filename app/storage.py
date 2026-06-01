"""
Storage for tasks
"""
from typing import Optional


class Storage:
    """In-memory storage for tasks"""

    def __init__(self):
        self.tasks = {}
        self.task_counter = 0

    def create_task(self, task_data: dict) -> dict:
        """Create a new task"""
        self.task_counter += 1
        task = {
            "id": self.task_counter,
            **task_data
        }
        self.tasks[self.task_counter] = task
        return task

    def get_task(self, task_id: int) -> Optional[dict]:
        """Get task by id"""
        return self.tasks.get(task_id)

    def get_user_tasks(self, owner_id: int, status: Optional[str] = None, min_priority: Optional[int] = None) -> list:
        """Get all tasks for a user with optional filters"""
        user_tasks = [
            task for task in self.tasks.values()
            if task["owner_id"] == owner_id
        ]

        if status:
            user_tasks = [task for task in user_tasks if task["status"] == status]

        if min_priority:
            user_tasks = [task for task in user_tasks if task["priority"] >= min_priority]

        return user_tasks

    def update_task_status(self, task_id: int, status: str) -> Optional[dict]:
        """Update task status"""
        task = self.tasks.get(task_id)
        if task:
            task["status"] = status
            return task
        return None

    def delete_task(self, task_id: int) -> bool:
        """Delete a task"""
        if task_id in self.tasks:
            del self.tasks[task_id]
            return True
        return False

    def clear(self):
        """Clear all tasks"""
        self.tasks = {}
        self.task_counter = 0

    def get_all_tasks(self) -> list:
        """Get all tasks (for admin stats)"""
        return list(self.tasks.values())


# Global storage instance
storage = Storage()

