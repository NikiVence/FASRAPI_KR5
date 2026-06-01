"""
Integration tests for tasks API
"""
import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.storage import storage


@pytest.fixture
def client():
    """Create test client"""
    return TestClient(app)


@pytest.fixture(autouse=True)
def clear_storage():
    """Clear storage before each test"""
    storage.clear()
    yield
    storage.clear()


class TestTaskCreation:
    """Test task creation"""

    def test_create_task_success(self, client):
        """Test successful task creation"""
        response = client.post(
            "/tasks",
            json={
                "title": "Подготовить тесты",
                "description": "Написать интеграционные тесты",
                "status": "todo",
                "priority": 4
            },
            headers={"X-User-Id": "10"}
        )

        assert response.status_code == 201
        data = response.json()
        assert data["title"] == "Подготовить тесты"
        assert data["owner_id"] == 10
        assert data["status"] == "todo"
        assert data["priority"] == 4
        assert "id" in data

    def test_create_task_title_too_short(self, client):
        """Test that title must be at least 3 characters"""
        response = client.post(
            "/tasks",
            json={
                "title": "ab",
                "status": "todo",
                "priority": 2
            },
            headers={"X-User-Id": "10"}
        )

        assert response.status_code == 422

    def test_create_task_no_user_id(self, client):
        """Test that X-User-Id header is required"""
        response = client.post(
            "/tasks",
            json={
                "title": "Test task",
                "status": "todo",
                "priority": 2
            }
        )

        assert response.status_code == 401


class TestGetTasks:
    """Test getting tasks"""

    def test_get_empty_tasks(self, client):
        """Test getting empty task list"""
        response = client.get(
            "/tasks",
            headers={"X-User-Id": "10"}
        )

        assert response.status_code == 200
        assert response.json() == []

    def test_user_sees_only_own_tasks(self, client):
        """Test that user sees only their tasks"""
        # Create task for user 10
        client.post(
            "/tasks",
            json={
                "title": "Task for user 10",
                "status": "todo",
                "priority": 2
            },
            headers={"X-User-Id": "10"}
        )

        # Create task for user 20
        client.post(
            "/tasks",
            json={
                "title": "Task for user 20",
                "status": "todo",
                "priority": 2
            },
            headers={"X-User-Id": "20"}
        )

        # User 10 should see only their task
        response = client.get(
            "/tasks",
            headers={"X-User-Id": "10"}
        )

        assert response.status_code == 200
        data = response.json()
        assert len(data) == 1
        assert data[0]["title"] == "Task for user 10"

    def test_filter_by_status(self, client):
        """Test filtering tasks by status"""
        # Create tasks with different statuses
        client.post(
            "/tasks",
            json={"title": "Task 1", "status": "todo", "priority": 1},
            headers={"X-User-Id": "10"}
        )
        client.post(
            "/tasks",
            json={"title": "Task 2", "status": "in_progress", "priority": 2},
            headers={"X-User-Id": "10"}
        )

        # Filter by status
        response = client.get(
            "/tasks?status_filter=todo",
            headers={"X-User-Id": "10"}
        )

        assert response.status_code == 200
        data = response.json()
        assert len(data) == 1
        assert data[0]["status"] == "todo"

    def test_filter_by_priority(self, client):
        """Test filtering tasks by minimum priority"""
        # Create tasks with different priorities
        client.post(
            "/tasks",
            json={"title": "Task 1", "status": "todo", "priority": 2},
            headers={"X-User-Id": "10"}
        )
        client.post(
            "/tasks",
            json={"title": "Task 2", "status": "todo", "priority": 4},
            headers={"X-User-Id": "10"}
        )

        # Filter by min priority
        response = client.get(
            "/tasks?min_priority=3",
            headers={"X-User-Id": "10"}
        )

        assert response.status_code == 200
        data = response.json()
        assert len(data) == 1
        assert data[0]["priority"] == 4


class TestGetTask:
    """Test getting single task"""

    def test_get_task_success(self, client):
        """Test getting single task"""
        # Create task
        create_response = client.post(
            "/tasks",
            json={"title": "Test task", "status": "todo", "priority": 2},
            headers={"X-User-Id": "10"}
        )
        task_id = create_response.json()["id"]

        # Get task
        response = client.get(
            f"/tasks/{task_id}",
            headers={"X-User-Id": "10"}
        )

        assert response.status_code == 200
        data = response.json()
        assert data["id"] == task_id
        assert data["title"] == "Test task"

    def test_get_task_not_found(self, client):
        """Test getting non-existent task"""
        response = client.get(
            "/tasks/999",
            headers={"X-User-Id": "10"}
        )

        assert response.status_code == 404

    def test_get_other_user_task(self, client):
        """Test that user cannot see other user's task"""
        # Create task for user 10
        create_response = client.post(
            "/tasks",
            json={"title": "Test task", "status": "todo", "priority": 2},
            headers={"X-User-Id": "10"}
        )
        task_id = create_response.json()["id"]

        # Try to get task as user 20
        response = client.get(
            f"/tasks/{task_id}",
            headers={"X-User-Id": "20"}
        )

        assert response.status_code == 404


class TestUpdateTask:
    """Test updating task status"""

    def test_update_task_status_success(self, client):
        """Test successful status update"""
        # Create task
        create_response = client.post(
            "/tasks",
            json={"title": "Test task", "status": "todo", "priority": 2},
            headers={"X-User-Id": "10"}
        )
        task_id = create_response.json()["id"]

        # Update status
        response = client.patch(
            f"/tasks/{task_id}/status",
            json={"status": "done"},
            headers={"X-User-Id": "10"}
        )

        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "done"

    def test_update_other_user_task(self, client):
        """Test that user cannot update other user's task"""
        # Create task for user 10
        create_response = client.post(
            "/tasks",
            json={"title": "Test task", "status": "todo", "priority": 2},
            headers={"X-User-Id": "10"}
        )
        task_id = create_response.json()["id"]

        # Try to update as user 20
        response = client.patch(
            f"/tasks/{task_id}/status",
            json={"status": "done"},
            headers={"X-User-Id": "20"}
        )

        assert response.status_code == 404


class TestDeleteTask:
    """Test deleting tasks"""

    def test_delete_task_success(self, client):
        """Test successful task deletion"""
        # Create task
        create_response = client.post(
            "/tasks",
            json={"title": "Test task", "status": "todo", "priority": 2},
            headers={"X-User-Id": "10"}
        )
        task_id = create_response.json()["id"]

        # Delete task
        response = client.delete(
            f"/tasks/{task_id}",
            headers={"X-User-Id": "10"}
        )

        assert response.status_code == 204

        # Verify task is deleted
        get_response = client.get(
            f"/tasks/{task_id}",
            headers={"X-User-Id": "10"}
        )
        assert get_response.status_code == 404

    def test_delete_other_user_task(self, client):
        """Test that user cannot delete other user's task"""
        # Create task for user 10
        create_response = client.post(
            "/tasks",
            json={"title": "Test task", "status": "todo", "priority": 2},
            headers={"X-User-Id": "10"}
        )
        task_id = create_response.json()["id"]

        # Try to delete as user 20
        response = client.delete(
            f"/tasks/{task_id}",
            headers={"X-User-Id": "20"}
        )

        assert response.status_code == 404


