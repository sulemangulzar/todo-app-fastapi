"""
Integration tests for the Todo API.

Uses an in-memory SQLite database so tests are isolated and fast.
"""

import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session, SQLModel, create_engine
from sqlmodel.pool import StaticPool

from app.database import get_session
from app.main import app

# ─── Fixtures ────────────────────────────────────────────────────────────────


@pytest.fixture(name="session")
def session_fixture():
    """Provide a fresh in-memory SQLite session for each test."""
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    SQLModel.metadata.create_all(engine)
    with Session(engine) as session:
        yield session
    SQLModel.metadata.drop_all(engine)


@pytest.fixture(name="client")
def client_fixture(session: Session):
    """Override the DB session with the test session and return a TestClient."""

    def get_session_override():
        return session

    app.dependency_overrides[get_session] = get_session_override
    with TestClient(app) as client:
        yield client
    app.dependency_overrides.clear()


# ─── Health ───────────────────────────────────────────────────────────────────


def test_health_check(client: TestClient):
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


# ─── GET /todos ───────────────────────────────────────────────────────────────


def test_get_todos_empty(client: TestClient):
    response = client.get("/api/v1/todos/")
    assert response.status_code == 200
    assert response.json() == []


def test_get_todos_returns_all(client: TestClient):
    client.post("/api/v1/todos/", json={"title": "Task A"})
    client.post("/api/v1/todos/", json={"title": "Task B"})

    response = client.get("/api/v1/todos/")
    assert response.status_code == 200
    assert len(response.json()) == 2


# ─── POST /todos ──────────────────────────────────────────────────────────────


def test_create_todo(client: TestClient):
    response = client.post("/api/v1/todos/", json={"title": "Buy groceries"})
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Buy groceries"
    assert data["completed"] is False
    assert "id" in data


def test_create_todo_defaults_completed_to_false(client: TestClient):
    response = client.post("/api/v1/todos/", json={"title": "No completed field"})
    assert response.status_code == 201
    assert response.json()["completed"] is False


def test_create_todo_empty_title_fails(client: TestClient):
    response = client.post("/api/v1/todos/", json={"title": ""})
    assert response.status_code == 422


def test_create_todo_title_too_long_fails(client: TestClient):
    response = client.post("/api/v1/todos/", json={"title": "x" * 101})
    assert response.status_code == 422


# ─── GET /todos/{id} ──────────────────────────────────────────────────────────


def test_get_todo_by_id(client: TestClient):
    created = client.post("/api/v1/todos/", json={"title": "Find me"}).json()
    response = client.get(f"/api/v1/todos/{created['id']}")
    assert response.status_code == 200
    assert response.json()["title"] == "Find me"


def test_get_todo_not_found(client: TestClient):
    response = client.get("/api/v1/todos/9999")
    assert response.status_code == 404
    assert response.json()["detail"] == "Todo not found"


# ─── PUT /todos/{id} ──────────────────────────────────────────────────────────


def test_update_todo(client: TestClient):
    created = client.post("/api/v1/todos/", json={"title": "Old title"}).json()
    response = client.put(
        f"/api/v1/todos/{created['id']}",
        json={"title": "New title", "completed": True},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "New title"
    assert data["completed"] is True


def test_update_todo_not_found(client: TestClient):
    response = client.put(
        "/api/v1/todos/9999",
        json={"title": "Doesn't exist", "completed": False},
    )
    assert response.status_code == 404


# ─── PATCH /todos/{id} ───────────────────────────────────────────────────────


def test_patch_todo_title_only(client: TestClient):
    created = client.post(
        "/api/v1/todos/", json={"title": "Original", "completed": True}
    ).json()
    response = client.patch(
        f"/api/v1/todos/{created['id']}", json={"title": "Patched title"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Patched title"
    assert data["completed"] is True  # unchanged


def test_patch_todo_completed_only(client: TestClient):
    created = client.post("/api/v1/todos/", json={"title": "Stay same"}).json()
    response = client.patch(f"/api/v1/todos/{created['id']}", json={"completed": True})
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Stay same"  # unchanged
    assert data["completed"] is True


def test_patch_todo_not_found(client: TestClient):
    response = client.patch("/api/v1/todos/9999", json={"completed": True})
    assert response.status_code == 404


# ─── DELETE /todos/{id} ───────────────────────────────────────────────────────


def test_delete_todo(client: TestClient):
    created = client.post("/api/v1/todos/", json={"title": "To delete"}).json()
    response = client.delete(f"/api/v1/todos/{created['id']}")
    assert response.status_code == 204
    assert response.content == b""  # 204 has no body


def test_delete_todo_removes_it(client: TestClient):
    created = client.post("/api/v1/todos/", json={"title": "Gone soon"}).json()
    client.delete(f"/api/v1/todos/{created['id']}")
    response = client.get(f"/api/v1/todos/{created['id']}")
    assert response.status_code == 404


def test_delete_todo_not_found(client: TestClient):
    response = client.delete("/api/v1/todos/9999")
    assert response.status_code == 404
