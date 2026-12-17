import pytest
from app import app, tasks

@pytest.fixture()
def client():
    tasks.clear()
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client

def test_health_endpoint(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.get_json()["status"] == "healthy"

def test_create_and_list_task(client):
    created = client.post("/tasks", json={"title": "Finish ESOF401"})
    assert created.status_code == 201
    assert created.get_json()["title"] == "Finish ESOF401"

    listed = client.get("/tasks")
    assert listed.status_code == 200
    assert len(listed.get_json()) == 1

def test_create_task_requires_title(client):
    response = client.post("/tasks", json={"title": " "})
    assert response.status_code == 400

def test_delete_task(client):
    created = client.post("/tasks", json={"title": "Temporary task"})
    task_id = created.get_json()["id"]

    deleted = client.delete(f"/tasks/{task_id}")
    assert deleted.status_code == 200
    assert client.get("/tasks").get_json() == []
