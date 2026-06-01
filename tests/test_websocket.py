"""
Integration tests for WebSocket chat
"""
import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.room_manager import room_manager


@pytest.fixture
def client():
    """Create test client"""
    return TestClient(app)


@pytest.fixture(autouse=True)
def clear_rooms():
    """Clear rooms before each test"""
    room_manager.rooms = {}
    yield
    room_manager.rooms = {}


class TestWebSocketConnection:
    """Test WebSocket connection"""

    def test_connect_with_valid_username(self, client):
        """Test connecting with valid username"""
        with client.websocket_connect("/ws/rooms/python?username=alice") as websocket:
            # Should receive user_joined message
            data = websocket.receive_json()
            assert data["type"] == "user_joined"
            assert data["username"] == "alice"
            assert data["room_id"] == "python"
            assert "alice" in data["users"]

    def test_connect_with_empty_username(self, client):
        """Test that empty username closes connection"""
        with pytest.raises(Exception):
            with client.websocket_connect("/ws/rooms/python?username=") as websocket:
                pass

    def test_connect_with_whitespace_username(self, client):
        """Test that whitespace-only username closes connection"""
        with pytest.raises(Exception):
            with client.websocket_connect("/ws/rooms/python?username=   ") as websocket:
                pass

    def test_connect_without_username(self, client):
        """Test connecting without username parameter"""
        with pytest.raises(Exception):
            with client.websocket_connect("/ws/rooms/python") as websocket:
                pass


class TestWebSocketMessaging:
    """Test WebSocket messaging"""

    def test_send_and_receive_message(self, client):
        """Test sending and receiving message"""
        with client.websocket_connect("/ws/rooms/python?username=alice") as websocket:
            # Receive user_joined message
            websocket.receive_json()

            # Send message
            websocket.send_json({
                "type": "message",
                "text": "Hello everyone"
            })

            # Receive message back
            data = websocket.receive_json()
            assert data["type"] == "message"
            assert data["username"] == "alice"
            assert data["text"] == "Hello everyone"
            assert data["room_id"] == "python"

    def test_multiple_clients_same_room(self, client):
        """Test that multiple clients in same room receive messages"""
        with client.websocket_connect("/ws/rooms/python?username=alice") as websocket1:
            # Alice joins
            websocket1.receive_json()

            with client.websocket_connect("/ws/rooms/python?username=bob") as websocket2:
                # Bob joins, Alice should receive notification
                bob_joined = websocket1.receive_json()
                assert bob_joined["type"] == "user_joined"
                assert bob_joined["username"] == "bob"

                # Bob should receive his own join notification
                websocket2.receive_json()

                # Alice sends message
                websocket1.send_json({
                    "type": "message",
                    "text": "Hi Bob"
                })

                # Both should receive the message
                alice_msg = websocket1.receive_json()
                bob_msg = websocket2.receive_json()

                assert alice_msg["text"] == "Hi Bob"
                assert bob_msg["text"] == "Hi Bob"
                assert alice_msg["username"] == "alice"
                assert bob_msg["username"] == "alice"

    def test_different_rooms_isolated(self, client):
        """Test that users in different rooms don't receive each other's messages"""
        with client.websocket_connect("/ws/rooms/python?username=alice") as ws_python:
            # Alice joins python room
            ws_python.receive_json()

            with client.websocket_connect("/ws/rooms/javascript?username=bob") as ws_js:
                # Bob joins javascript room
                ws_js.receive_json()

                # Alice sends message
                ws_python.send_json({
                    "type": "message",
                    "text": "Python message"
                })

                # Alice receives her message
                msg = ws_python.receive_json()
                assert msg["text"] == "Python message"

                # Bob should not receive Alice's message
                # We check by sending a message and ensuring we get our own back
                ws_js.send_json({
                    "type": "message",
                    "text": "JS message"
                })

                msg = ws_js.receive_json()
                assert msg["text"] == "JS message"

    def test_message_too_long(self, client):
        """Test that long messages are rejected"""
        with client.websocket_connect("/ws/rooms/python?username=alice") as websocket:
            # Receive join notification
            websocket.receive_json()

            # Send long message
            long_text = "x" * 301
            websocket.send_json({
                "type": "message",
                "text": long_text
            })

            # Should receive error
            data = websocket.receive_json()
            assert data["type"] == "error"
            assert "too long" in data["detail"]

    def test_message_exactly_300_chars(self, client):
        """Test that 300 character message is allowed"""
        with client.websocket_connect("/ws/rooms/python?username=alice") as websocket:
            # Receive join notification
            websocket.receive_json()

            # Send 300 character message
            text_300 = "x" * 300
            websocket.send_json({
                "type": "message",
                "text": text_300
            })

            # Should receive the message back
            data = websocket.receive_json()
            assert data["type"] == "message"
            assert data["text"] == text_300


class TestWebSocketDisconnection:
    """Test WebSocket disconnection"""

    def test_disconnect_user_removed_from_list(self, client):
        """Test that disconnected user is removed from room"""
        with client.websocket_connect("/ws/rooms/python?username=alice") as websocket1:
            # Alice joins
            websocket1.receive_json()

            with client.websocket_connect("/ws/rooms/python?username=bob") as websocket2:
                # Bob joins
                websocket1.receive_json()
                websocket2.receive_json()

                # Check room has 2 users
                response = client.get("/rooms/python/users")
                assert len(response.json()["users"]) == 2

            # Bob disconnects, Alice should receive user_left
            data = websocket1.receive_json()
            assert data["type"] == "user_left"
            assert data["username"] == "bob"

            # Check room now has 1 user
            response = client.get("/rooms/python/users")
            assert len(response.json()["users"]) == 1
            assert response.json()["users"][0] == "alice"


class TestRoomUsers:
    """Test GET /rooms/{room_id}/users endpoint"""

    def test_get_room_users_empty(self, client):
        """Test getting users from empty room"""
        response = client.get("/rooms/python/users")

        assert response.status_code == 200
        data = response.json()
        assert data["room_id"] == "python"
        assert data["users"] == []

    def test_get_room_users_multiple(self, client):
        """Test getting users from room with multiple users"""
        with client.websocket_connect("/ws/rooms/python?username=alice") as ws1:
            ws1.receive_json()

            with client.websocket_connect("/ws/rooms/python?username=bob") as ws2:
                ws2.receive_json()
                ws1.receive_json()

                response = client.get("/rooms/python/users")

                assert response.status_code == 200
                data = response.json()
                assert set(data["users"]) == {"alice", "bob"}

