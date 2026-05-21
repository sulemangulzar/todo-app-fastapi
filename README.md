# ✅ Todo API

A clean, production-ready REST API for managing todos, built with **FastAPI** and **SQLModel**.

---

## ✨ Features

- **Full CRUD** — Create, Read, Update, and Delete todos
- **PUT & PATCH** — Full replacement and partial update support
- **Input validation** — Title length enforced (1–100 chars), proper 422 responses
- **Correct HTTP status codes** — `201 Created`, `204 No Content`, `404 Not Found`, `422 Unprocessable Entity`
- **Auto-generated API docs** — Swagger UI (`/docs`) and ReDoc (`/redoc`) out of the box
- **Configurable database** — SQLite by default; switch to PostgreSQL via an env var
- **Async-safe sessions** — Per-request DB sessions with proper teardown
- **Full test suite** — 18 integration tests with an in-memory SQLite database
- **Health check** endpoint

---

## 🛠 Tech Stack

| Layer       | Technology                          |
|-------------|-------------------------------------|
| Framework   | [FastAPI](https://fastapi.tiangolo.com) 0.136+ |
| ORM         | [SQLModel](https://sqlmodel.tiangolo.com) 0.0.38+ |
| Database    | SQLite (default) / PostgreSQL       |
| Server      | [Uvicorn](https://www.uvicorn.org) (ASGI) |
| Validation  | Pydantic v2 (bundled with FastAPI)  |
| Testing     | pytest + HTTPX + FastAPI TestClient |
| Package mgr | [uv](https://github.com/astral-sh/uv) |
| Language    | Python 3.13+                        |

---

## 📁 Project Structure

```
todo-api/
├── app/
│   ├── __init__.py
│   ├── main.py          # FastAPI app, middleware, router registration
│   ├── database.py      # Engine, session factory, SessionDep
│   ├── models/
│   │   ├── __init__.py
│   │   └── todo.py      # SQLModel table definition
│   ├── schemas/
│   │   ├── __init__.py
│   │   └── todo.py      # Pydantic request/response schemas
│   └── routers/
│       ├── __init__.py
│       └── todos.py     # All /todos CRUD endpoints
├── tests/
│   ├── __init__.py
│   └── test_todos.py    # 18 integration tests
├── .env.example         # Environment variable template
├── .gitignore
├── pyproject.toml       # Dependencies and project metadata
├── uv.lock              # Locked dependency versions
└── README.md
```

---

## 🚀 Getting Started

### Prerequisites

- Python 3.13+
- [uv](https://github.com/astral-sh/uv) (`pip install uv` or `brew install uv`)

### 1. Clone the repository

```bash
git clone https://github.com/your-username/todo-api.git
cd todo-api
```

### 2. Set up the environment

```bash
# Install dependencies into a local .venv
uv sync

# (Optional) install dev dependencies for testing
uv sync --extra dev
```

### 3. Configure environment variables

```bash
cp .env.example .env
# Edit .env if needed (SQLite works with no changes)
```

### 4. Run the server

```bash
uv run uvicorn app.main:app --reload
```

The API will be available at **http://localhost:8000**

---

## 📖 API Reference

Base URL: `http://localhost:8000/api/v1`

Interactive docs: [http://localhost:8000/docs](http://localhost:8000/docs)

### Endpoints

| Method   | Endpoint         | Description              | Status |
|----------|------------------|--------------------------|--------|
| `GET`    | `/`              | Health check             | 200    |
| `GET`    | `/api/v1/todos/` | List all todos           | 200    |
| `POST`   | `/api/v1/todos/` | Create a new todo        | 201    |
| `GET`    | `/api/v1/todos/{id}` | Get a single todo    | 200    |
| `PUT`    | `/api/v1/todos/{id}` | Full update (all fields required) | 200 |
| `PATCH`  | `/api/v1/todos/{id}` | Partial update (any field optional) | 200 |
| `DELETE` | `/api/v1/todos/{id}` | Delete a todo        | 204    |

### Request / Response Examples

**Create a todo**
```http
POST /api/v1/todos/
Content-Type: application/json

{
  "title": "Buy groceries",
  "completed": false
}
```
```json
// 201 Created
{
  "id": 1,
  "title": "Buy groceries",
  "completed": false
}
```

**Partial update (PATCH)**
```http
PATCH /api/v1/todos/1
Content-Type: application/json

{
  "completed": true
}
```
```json
// 200 OK — only `completed` changed, `title` is untouched
{
  "id": 1,
  "title": "Buy groceries",
  "completed": true
}
```

**Error response**
```json
// 404 Not Found
{
  "detail": "Todo not found"
}
```

---

## 🧪 Running Tests

```bash
# Install dev dependencies
uv sync --extra dev

# Run all tests
uv run pytest

# Run with verbose output
uv run pytest -v

# Run a specific test file
uv run pytest tests/test_todos.py -v
```

Tests use an **in-memory SQLite database** — no external setup required. Each test gets a fresh, isolated database session.

---

## ⚙️ Environment Variables

| Variable       | Default                  | Description                            |
|----------------|--------------------------|----------------------------------------|
| `DATABASE_URL` | `sqlite:///./todo.db`    | SQLAlchemy-compatible DB connection URL |

To use PostgreSQL:
```env
DATABASE_URL=postgresql://user:password@localhost:5432/todo_db
```

---

## 🐛 Known Issues Fixed

| Bug | Where | Fix |
|-----|-------|-----|
| `Field(le=100)` on a string field | `models/todo.py` | Changed to `Field(max_length=100)` — `le` is a numeric constraint |
| `unicorn` typo in dependencies | `pyproject.toml` | Removed (was the unrelated CPU emulator package) |
| `update_todo` mixed `update_data`/`todo` references | `routers/todos.py` | Cleaned up to use `todo` consistently |
| Delete returned a JSON body | `routers/todos.py` | Now returns `204 No Content` with no body |
| Static file / frontend serving in API | `main.py` | Removed — API is backend-only |
