"""
Dependencies for the application
"""
from fastapi import Header, HTTPException, status, Depends
from typing import Optional
from app.schemas import User
from app.storage import storage as global_storage


async def get_current_user(x_user_id: Optional[int] = Header(None), x_user_role: str = Header("user")) -> User:
    """
    Get current user from headers
    """
    if x_user_id is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="X-User-Id header is required")

    return User(id=x_user_id, role=x_user_role)


async def require_admin(current_user: User = Depends(get_current_user)) -> User:
    """
    Check if current user is admin
    """
    if current_user.role != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only admins can access this")

    return current_user


def get_storage():
    """
    Get storage instance
    """
    return global_storage


