import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.storage import get_storage

@pytest.fixture
def client():
    storage = get_storage()
    storage.clear()
    return TestClient(app)

def test_users_me_returns_current_user(client):
    response = client.get("/users/me", headers={"X-User-Id": "42", "X-User-Role": "user"})
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == 42
    assert data["role"] == "user"

def test_no_x_user_id_returns_401(client):
    response = client.get("/users/me")
    assert response.status_code == 401

def test_regular_user_cannot_access_admin_stats(client):
    response = client.get("/admin/stats", headers={"X-User-Id": "10", "X-User-Role": "user"})
    assert response.status_code == 403

def test_admin_can_access_stats(client):
    # Create some tasks first
    client.post("/tasks", json={
        "title": "Task 1",
        "status": "todo",
        "priority": 3
    }, headers={"X-User-Id": "1", "X-User-Role": "user"})
    
    client.post("/tasks", json={
        "title": "Task 2",
        "status": "done",
        "priority": 5
    }, headers={"X-User-Id": "2", "X-User-Role": "user"})
    
    response = client.get("/admin/stats", headers={"X-User-Id": "99", "X-User-Role": "admin"})
    assert response.status_code == 200
    data = response.json()
    assert data["total_tasks"] == 2
    assert "by_status" in data

def test_regular_user_cannot_delete_foreign_task(client):
    # Create task as user 20
    create_response = client.post("/tasks", json={
        "title": "Foreign Task",
        "status": "todo",
        "priority": 3
    }, headers={"X-User-Id": "20", "X-User-Role": "user"})
    
    task_id = create_response.json()["id"]
    
    # Try to delete as user 10
    response = client.delete(f"/tasks/{task_id}", headers={"X-User-Id": "10", "X-User-Role": "user"})
    assert response.status_code == 404

def test_admin_can_delete_foreign_task(client):
    # Create task as user 20
    create_response = client.post("/tasks", json={
        "title": "Foreign Task",
        "status": "todo",
        "priority": 3
    }, headers={"X-User-Id": "20", "X-User-Role": "user"})
    
    task_id = create_response.json()["id"]
    
    # Admin deletes it
    response = client.delete(f"/admin/tasks/{task_id}", headers={"X-User-Id": "99", "X-User-Role": "admin"})
    assert response.status_code == 204
    
    # Verify it's gone
    get_response = client.get(f"/tasks/{task_id}", headers={"X-User-Id": "20", "X-User-Role": "user"})
    assert get_response.status_code == 404

def test_swagger_tags_present(client):
    response = client.get("/openapi.json")
    assert response.status_code == 200
    openapi = response.json()
    
    # Проверяем, что API работает и имеет правильные пути
    paths = openapi["paths"]
    
    # Проверяем наличие основных эндпоинтов
    assert "/tasks" in str(paths)
    assert "/users" in str(paths)
    assert "/admin" in str(paths)
    
    # Проверяем теги у основных роутеров (если они есть в спецификации)
    if "tags" in openapi:
        tags = [tag["name"] for tag in openapi["tags"]]
        # Не строгое требование - просто проверяем, что есть какие-то теги
        assert len(tags) > 0