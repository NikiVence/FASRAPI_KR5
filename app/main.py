"""
Main FastAPI application
"""
import os
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, status
from fastapi.middleware.cors import CORSMiddleware
from app.schemas import HealthResponse, RoomUsers
from app.routers import tasks, users, admin
from app.room_manager import room_manager
from app.dependencies import get_current_user

app = FastAPI(title="Task Management API")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(tasks.router)
app.include_router(users.router)
app.include_router(admin.router)


@app.get("/health", response_model=HealthResponse)
async def health_check() -> HealthResponse:
    """Health check endpoint"""
    env = os.getenv("APP_ENV", "local")
    return HealthResponse(status="ok", env=env)


@app.get("/rooms/{room_id}/users", response_model=RoomUsers)
async def get_room_users(room_id: str) -> RoomUsers:
    """Get active users in room"""
    users = room_manager.get_users(room_id)
    return RoomUsers(room_id=room_id, users=users)


@app.websocket("/ws/rooms/{room_id}")
async def websocket_endpoint(websocket: WebSocket, room_id: str, username: str = ""):
    """WebSocket endpoint for chat rooms"""
    # Validate username
    if not username or username.strip() == "":
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
        return

    username = username.strip()

    # Accept connection
    await websocket.accept()

    # Connect user to room
    room_manager.connect(room_id, username, websocket)

    # Broadcast user joined
    await room_manager.broadcast(room_id, {
        "type": "user_joined",
        "room_id": room_id,
        "username": username,
        "users": room_manager.get_users(room_id)
    })

    try:
        while True:
            # Receive message from client
            data = await websocket.receive_json()

            # Handle message
            if data.get("type") == "message":
                message_text = data.get("text", "")

                # Check message length
                if len(message_text) > 300:
                    await websocket.send_json({
                        "type": "error",
                        "detail": "Message is too long"
                    })
                else:
                    # Broadcast message to all users in room
                    await room_manager.broadcast(room_id, {
                        "type": "message",
                        "room_id": room_id,
                        "username": username,
                        "text": message_text
                    })

    except WebSocketDisconnect:
        # Disconnect user from room
        room_manager.disconnect(room_id, username)

        # Broadcast user left
        await room_manager.broadcast(room_id, {
            "type": "user_left",
            "room_id": room_id,
            "username": username,
            "users": room_manager.get_users(room_id)
        })

