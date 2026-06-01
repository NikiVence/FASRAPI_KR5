"""
WebSocket room manager
"""
from typing import Dict, Set
from fastapi import WebSocket


class RoomManager:
    """Manager for WebSocket rooms"""

    def __init__(self):
        self.rooms: Dict[str, Dict[str, WebSocket]] = {}

    def connect(self, room_id: str, username: str, websocket: WebSocket):
        """Connect user to room"""
        if room_id not in self.rooms:
            self.rooms[room_id] = {}

        self.rooms[room_id][username] = websocket

    def disconnect(self, room_id: str, username: str):
        """Disconnect user from room"""
        if room_id in self.rooms:
            self.rooms[room_id].pop(username, None)
            if not self.rooms[room_id]:
                del self.rooms[room_id]

    async def broadcast(self, room_id: str, payload: dict):
        """Broadcast message to all users in room"""
        if room_id in self.rooms:
            for websocket in list(self.rooms[room_id].values()):
                try:
                    await websocket.send_json(payload)
                except Exception:
                    pass

    def get_users(self, room_id: str) -> list:
        """Get list of users in room"""
        if room_id in self.rooms:
            return list(self.rooms[room_id].keys())
        return []


# Global room manager instance
room_manager = RoomManager()

