from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app


@pytest.fixture()
def client() -> Generator[TestClient, None, None]:
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)

    def override_get_db() -> Generator[Session, None, None]:
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


def test_task_crud_flow(client: TestClient) -> None:
    create_response = client.post(
        "/tasks",
        json={
            "title": "Ship API",
            "description": "Build task manager backend",
            "priority": "high",
        },
    )
    assert create_response.status_code == 201
    created = create_response.json()
    assert created["title"] == "Ship API"
    assert created["status"] == "todo"

    list_response = client.get("/tasks", params={"priority": "high"})
    assert list_response.status_code == 200
    assert list_response.json()["total"] == 1

    update_response = client.patch(
        f"/tasks/{created['id']}",
        json={"status": "done"},
    )
    assert update_response.status_code == 200
    assert update_response.json()["status"] == "done"

    delete_response = client.delete(f"/tasks/{created['id']}")
    assert delete_response.status_code == 204

    missing_response = client.get(f"/tasks/{created['id']}")
    assert missing_response.status_code == 404


def test_search_and_sort(client: TestClient) -> None:
    client.post("/tasks", json={"title": "Write README", "priority": "medium"})
    client.post("/tasks", json={"title": "Add tests", "priority": "high"})

    response = client.get(
        "/tasks",
        params={"search": "Add", "sort_by": "title", "order": "asc"},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 1
    assert body["items"][0]["title"] == "Add tests"
