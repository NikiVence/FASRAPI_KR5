"""
Integration tests for dependencies and routing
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


class TestDependencies:
    """Test dependency injection"""

    def test_get_current_user_success(self, client):
        """Test getting current user with valid headers"""
        response = client.get(
            "/users/me",
            headers={"X-User-Id": "10", "X-User-Role": "user"}
        )

        assert response.status_code == 200
        data = response.json()
        assert data["id"] == 10
        assert data["role"] == "user"

    def test_get_current_user_no_header(self, client):
        """Test getting current user without X-User-Id header"""
        response = client.get("/users/me")

        assert response.status_code == 401

    def test_get_current_user_with_admin_role(self, client):
        """Test getting current user with admin role"""
        response = client.get(
            "/users/me",
            headers={"X-User-Id": "10", "X-User-Role": "admin"}
        )

        assert response.status_code == 200
        data = response.json()
        assert data["role"] == "admin"


class TestTaskRouting:
    """Test task routing requires authentication"""

    def test_create_task_requires_auth(self, client):
        """Test that creating task requires authentication"""
        response = client.post(
            "/tasks",
            json={"title": "Test", "status": "todo", "priority": 1}
        )

        assert response.status_code == 401

    def test_get_tasks_requires_auth(self, client):
        """Test that getting tasks requires authentication"""
        response = client.get("/tasks")

        assert response.status_code == 401


class TestAdminRouting:
    """Test admin routing"""

    def test_get_stats_requires_admin(self, client):
        """Test that stats endpoint requires admin role"""
        response = client.get(
            "/admin/stats",
            headers={"X-User-Id": "10", "X-User-Role": "user"}
        )

        assert response.status_code == 403

    def test_get_stats_as_admin(self, client):
        """Test that admin can access stats"""
        # Create some tasks
        client.post(
            "/tasks",
            json={"title": "Task 1", "status": "todo", "priority": 1},
            headers={"X-User-Id": "10"}
        )
        client.post(
            "/tasks",
            json={"title": "Task 2", "status": "done", "priority": 2},
            headers={"X-User-Id": "10"}
        )

        response = client.get(
            "/admin/stats",
            headers={"X-User-Id": "20", "X-User-Role": "admin"}
        )

        assert response.status_code == 200
        data = response.json()
        assert data["total_tasks"] == 2
        assert data["by_status"]["todo"] == 1
        assert data["by_status"]["done"] == 1

    def test_admin_can_delete_any_task(self, client):
        """Test that admin can delete any task"""
        # Create task as user 10
        create_response = client.post(
            "/tasks",
            json={"title": "Task", "status": "todo", "priority": 1},
            headers={"X-User-Id": "10"}
        )
        task_id = create_response.json()["id"]

        # Admin deletes task
        response = client.delete(
            f"/admin/tasks/{task_id}",
            headers={"X-User-Id": "20", "X-User-Role": "admin"}
        )

        assert response.status_code == 204

        # Verify task is deleted
        get_response = client.get(
            f"/tasks/{task_id}",
            headers={"X-User-Id": "10"}
        )
        assert get_response.status_code == 404

    def test_user_cannot_delete_other_user_task(self, client):
        """Test that regular user cannot delete other user's task"""
        # Create task as user 10
        create_response = client.post(
            "/tasks",
            json={"title": "Task", "status": "todo", "priority": 1},
            headers={"X-User-Id": "10"}
        )
        task_id = create_response.json()["id"]

        # User 20 tries to delete task
        response = client.delete(
            f"/tasks/{task_id}",
            headers={"X-User-Id": "20"}
        )

        assert response.status_code == 404

    def test_user_can_delete_own_task(self, client):
        """Test that user can delete their own task"""
        # Create task
        create_response = client.post(
            "/tasks",
            json={"title": "Task", "status": "todo", "priority": 1},
            headers={"X-User-Id": "10"}
        )
        task_id = create_response.json()["id"]

        # User deletes their own task
        response = client.delete(
            f"/tasks/{task_id}",
            headers={"X-User-Id": "10"}
        )

        assert response.status_code == 204


class TestHealthEndpoint:
    """Test health check endpoint"""

    def test_health_check_local(self, client):
        """Test health check returns ok status"""
        response = client.get("/health")

        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "ok"
        # In local environment, env should be "local"
        assert data["env"] == "local"


class TestRouterTags:
    """Test that routes are properly tagged for Swagger"""

    def test_swagger_schema_has_tags(self, client):
        """Test that Swagger schema has proper tags"""
        response = client.get("/openapi.json")

        assert response.status_code == 200
        schema = response.json()

        # Check that tags exist
        tags = set()
        for path_info in schema.get("paths", {}).values():
            for method_info in path_info.values():
                if isinstance(method_info, dict) and "tags" in method_info:
                    tags.update(method_info["tags"])

        # Should have at least tasks, users, and admin tags
        assert "tasks" in tags
        assert "users" in tags
        assert "admin" in tags


class TestIntegrationScenarios:
    """Test complex integration scenarios"""

    def test_full_task_lifecycle(self, client):
        """Test complete task lifecycle"""
        # Create task
        create_response = client.post(
            "/tasks",
            json={
                "title": "Complete task",
                "description": "A full lifecycle task",
                "status": "todo",
                "priority": 3
            },
            headers={"X-User-Id": "10"}
        )
        assert create_response.status_code == 201
        task = create_response.json()
        task_id = task["id"]

        # Verify in list
        list_response = client.get(
            "/tasks",
            headers={"X-User-Id": "10"}
        )
        assert list_response.status_code == 200
        assert len(list_response.json()) == 1

        # Update status
        update_response = client.patch(
            f"/tasks/{task_id}/status",
            json={"status": "in_progress"},
            headers={"X-User-Id": "10"}
        )
        assert update_response.status_code == 200
        assert update_response.json()["status"] == "in_progress"

        # Delete task
        delete_response = client.delete(
            f"/tasks/{task_id}",
            headers={"X-User-Id": "10"}
        )
        assert delete_response.status_code == 204

        # Verify deleted
        list_response = client.get(
            "/tasks",
            headers={"X-User-Id": "10"}
        )
        assert len(list_response.json()) == 0

    def test_multi_user_scenario(self, client):
        """Test scenario with multiple users"""
        # User 10 creates tasks
        user10_task1 = client.post(
            "/tasks",
            json={"title": "User 10 task 1", "status": "todo", "priority": 1},
            headers={"X-User-Id": "10"}
        ).json()

        user10_task2 = client.post(
            "/tasks",
            json={"title": "User 10 task 2", "status": "done", "priority": 2},
            headers={"X-User-Id": "10"}
        ).json()

        # User 20 creates task
        user20_task = client.post(
            "/tasks",
            json={"title": "User 20 task", "status": "todo", "priority": 3},
            headers={"X-User-Id": "20"}
        ).json()

        # Admin checks stats (all tasks)
        stats_response = client.get(
            "/admin/stats",
            headers={"X-User-Id": "99", "X-User-Role": "admin"}
        )
        assert stats_response.status_code == 200
        stats = stats_response.json()
        assert stats["total_tasks"] == 3

        # User 10 sees only their tasks
        user10_tasks = client.get(
            "/tasks",
            headers={"X-User-Id": "10"}
        ).json()
        assert len(user10_tasks) == 2

        # User 20 sees only their tasks
        user20_tasks = client.get(
            "/tasks",
            headers={"X-User-Id": "20"}
        ).json()
        assert len(user20_tasks) == 1


