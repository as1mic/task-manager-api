# Task Manager API

Portfolio-ready backend API for task management built with FastAPI, SQLite and SQLAlchemy.

## Features

- Create, read, update and delete tasks
- JSON HTTP API
- SQLite persistence
- Filtering by status and priority
- Search by title
- Sorting by `created_at`, `updated_at`, `title`, `status` and `priority`
- Pagination with `limit` and `offset`
- Interactive API docs through Swagger UI

## Project Structure

```text
app/
  main.py            FastAPI app entry point
  database.py        SQLite connection and DB session dependency
  models.py          SQLAlchemy database models
  schemas.py         Pydantic request/response schemas
  crud.py            Database operations
  routers/
    tasks.py         Task HTTP endpoints
```

## Setup

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

You can also override the default SQLite URL:

```bash
set DATABASE_URL=sqlite:///./custom.db
```

## Run

```bash
uvicorn app.main:app --reload
```

Then open:

- API docs: <http://127.0.0.1:8000/docs>
- Health check: <http://127.0.0.1:8000/health>

## Endpoints

| Method | Path | Description |
| --- | --- | --- |
| `POST` | `/tasks` | Create a task |
| `GET` | `/tasks` | List tasks |
| `GET` | `/tasks/{task_id}` | Get one task |
| `PATCH` | `/tasks/{task_id}` | Update a task |
| `DELETE` | `/tasks/{task_id}` | Delete a task |

## Example Requests

Create a task:

```bash
curl -X POST http://127.0.0.1:8000/tasks ^
  -H "Content-Type: application/json" ^
  -d "{\"title\":\"Finish portfolio API\",\"description\":\"Build CRUD with filters\",\"priority\":\"high\"}"
```

List filtered and sorted tasks:

```bash
curl "http://127.0.0.1:8000/tasks?status=todo&priority=high&sort_by=created_at&order=desc"
```

Update a task:

```bash
curl -X PATCH http://127.0.0.1:8000/tasks/1 ^
  -H "Content-Type: application/json" ^
  -d "{\"status\":\"done\"}"
```

## Tests

```bash
pytest
```
