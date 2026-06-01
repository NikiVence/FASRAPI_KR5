"""
Users router
"""
from fastapi import APIRouter, HTTPException, status, Depends
from app.schemas import User
from app.dependencies import get_current_user

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/me", response_model=User)
async def get_current_user_endpoint(
    current_user: User = Depends(get_current_user)
) -> User:
    """Get current user info"""
    return current_user


@router.get("/{user_id}", response_model=User)
async def get_user(
    user_id: int,
    current_user: User = Depends(get_current_user)
) -> User:
    """Get user by id"""
    # For this simple implementation, we just return a user object
    # In a real app, we would query a database
    return User(id=user_id, role="user")

