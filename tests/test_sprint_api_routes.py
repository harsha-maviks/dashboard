from types import SimpleNamespace
from uuid import uuid4

from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.api.v1.sprints import router, sprint_service
from app.core.error_handlers import register_exception_handlers
from app.core.exceptions import SprintStateConflictException


def sprint_response(project_id):
    return SimpleNamespace(
        id=uuid4(),
        project_id=project_id,
        name="Sprint 1",
        goal="Goal",
        start_date=None,
        end_date=None,
        status="PLANNED",
        created_at="2026-01-01T00:00:00Z",
    )


def test_create_sprint_route(monkeypatch):
    app = FastAPI()
    app.include_router(router)
    app.dependency_overrides[__import__("app.db.session", fromlist=["get_db"]).get_db] = lambda: object()
    project_id = uuid4()
    response_sprint = sprint_response(project_id)
    captured = {}

    def fake_create(db, project_id, schema):
        captured.update(project_id=project_id)
        return response_sprint

    monkeypatch.setattr(sprint_service, "create_sprint", fake_create)

    response = TestClient(app).post(
        f"/projects/{project_id}/sprints",
        json={
            "project_id": str(project_id),
            "name": "Sprint 1",
            "goal": "Goal",
        },
    )

    assert response.status_code == 201
    assert captured["project_id"] == project_id


def test_start_sprint_route(monkeypatch):
    app = FastAPI()
    app.include_router(router)
    app.dependency_overrides[__import__("app.db.session", fromlist=["get_db"]).get_db] = lambda: object()
    project_id = uuid4()
    sprint_id = uuid4()
    response_sprint = sprint_response(project_id)
    response_sprint.status = "ACTIVE"
    captured = {}

    def fake_start(db, sprint_id, project_id):
        captured.update(sprint_id=sprint_id, project_id=project_id)
        return response_sprint

    monkeypatch.setattr(sprint_service, "start_sprint", fake_start)

    response = TestClient(app).post(
        f"/projects/{project_id}/sprints/{sprint_id}/start"
    )

    assert response.status_code == 200
    assert captured == {"sprint_id": sprint_id, "project_id": project_id}


def test_complete_sprint_route_with_optional_target(monkeypatch):
    app = FastAPI()
    app.include_router(router)
    app.dependency_overrides[__import__("app.db.session", fromlist=["get_db"]).get_db] = lambda: object()
    project_id = uuid4()
    sprint_id = uuid4()
    target_id = uuid4()
    response_sprint = sprint_response(project_id)
    response_sprint.status = "COMPLETED"
    captured = {}

    def fake_complete(db, sprint_id, target_sprint_id):
        captured.update(sprint_id=sprint_id, target_sprint_id=target_sprint_id)
        return response_sprint

    monkeypatch.setattr(sprint_service, "complete_sprint", fake_complete)

    response = TestClient(app).post(
        f"/projects/{project_id}/sprints/{sprint_id}/complete",
        json={"target_sprint_id": str(target_id)},
    )

    assert response.status_code == 200
    assert captured == {"sprint_id": sprint_id, "target_sprint_id": target_id}


def test_reorder_backlog_route(monkeypatch):
    app = FastAPI()
    app.include_router(router)
    app.dependency_overrides[__import__("app.db.session", fromlist=["get_db"]).get_db] = lambda: object()
    project_id = uuid4()
    item_id = uuid4()
    captured = {}

    def fake_reorder(db, project_id, item_order_map):
        captured.update(project_id=project_id, item_order_map=item_order_map)

    monkeypatch.setattr(sprint_service, "reorder_backlog", fake_reorder)

    response = TestClient(app).put(
        f"/projects/{project_id}/sprints/backlog/order",
        json={"item_positions": {str(item_id): 1}},
    )

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
    assert captured["project_id"] == project_id
    assert captured["item_order_map"] == {item_id: 1}


def test_sprint_domain_error_uses_registered_handler(monkeypatch):
    app = FastAPI()
    register_exception_handlers(app)
    app.include_router(router)
    app.dependency_overrides[__import__("app.db.session", fromlist=["get_db"]).get_db] = lambda: object()
    project_id = uuid4()
    sprint_id = uuid4()

    def fake_start(db, sprint_id, project_id):
        raise SprintStateConflictException(str(sprint_id), "not planned")

    monkeypatch.setattr(sprint_service, "start_sprint", fake_start)

    response = TestClient(app).post(
        f"/projects/{project_id}/sprints/{sprint_id}/start"
    )

    assert response.status_code == 409
    assert response.json()["error"] == "SPRINT_STATE_CONFLICT"
