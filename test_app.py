import pytest
import app as app_module
from app import app


@pytest.fixture(autouse=True)
def reset():
    app_module.tasks.clear()
    app_module.next_id = 1


@pytest.fixture
def client():
    return app.test_client()


def test_home_page(client):
    res = client.get("/")
    assert res.status_code == 200
    assert "Gestionnaire de tâches".encode() in res.data


def test_health(client):
    assert client.get("/health").get_json()["status"] == "ok"


def test_add_task(client):
    res = client.post("/api/tasks", json={"title": "Apprendre Jenkins", "priority": "haute"})
    assert res.status_code == 201
    assert res.get_json()["title"] == "Apprendre Jenkins"
    assert res.get_json()["done"] is False


def test_add_task_without_title(client):
    res = client.post("/api/tasks", json={"title": "   "})
    assert res.status_code == 400


def test_add_task_invalid_priority(client):
    res = client.post("/api/tasks", json={"title": "Test", "priority": "urgente"})
    assert res.status_code == 400


def test_toggle_task(client):
    client.post("/api/tasks", json={"title": "Tâche"})
    res = client.put("/api/tasks/1")
    assert res.get_json()["done"] is True
    res = client.put("/api/tasks/1")
    assert res.get_json()["done"] is False


def test_delete_task(client):
    client.post("/api/tasks", json={"title": "A supprimer"})
    assert client.delete("/api/tasks/1").status_code == 200
    assert client.get("/api/tasks").get_json()["tasks"] == []


def test_unknown_task(client):
    assert client.put("/api/tasks/99").status_code == 404
    assert client.delete("/api/tasks/99").status_code == 404


def test_stats(client):
    client.post("/api/tasks", json={"title": "T1"})
    client.post("/api/tasks", json={"title": "T2"})
    client.put("/api/tasks/1")
    stats = client.get("/api/tasks").get_json()["stats"]
    assert stats == {"total": 2, "done": 1, "pending": 1, "percent": 50}