"""
Schemes for the application
"""
from pydantic import BaseModel, Field
from typing import Optional, Literal


class TaskCreate(BaseModel):
    """Schema for creating a task"""
    title: str = Field(..., min_length=3, max_length=80)
    description: Optional[str] = None
    status: Literal["todo", "in_progress", "done"] = "todo"
    priority: int = Field(..., ge=1, le=5)


class TaskUpdate(BaseModel):
    """Schema for updating task status"""
    status: Literal["todo", "in_progress", "done"]


class Task(BaseModel):
    """Schema for task response"""
    id: int
    title: str
    description: Optional[str]
    status: str
    priority: int
    owner_id: int


class User(BaseModel):
    """Schema for user"""
    id: int
    role: str


class HealthResponse(BaseModel):
    """Schema for health check response"""
    status: str
    env: Optional[str] = None


class RoomUsers(BaseModel):
    """Schema for room users response"""
    room_id: str
    users: list[str]


class Stats(BaseModel):
    """Schema for stats response"""
    total_tasks: int
    by_status: dict

