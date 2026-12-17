from types import SimpleNamespace
from uuid import uuid4

from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.api.v1.work_items import (
    get_current_user_id,
    router,
    work_item_service,
)
from app.core.error_handlers import register_exception_handlers
from app.core.exceptions import WorkItemNotFoundException


def test_create_route_invokes_service_and_returns_201(monkeypatch):
    app = FastAPI()
    register_exception_handlers(app)
    app.include_router(router)
    app.dependency_overrides[get_current_user_id] = lambda: uuid4()

    captured = {}
    response_item = SimpleNamespace(
        id=uuid4(),
        project_id=uuid4(),
        ticket_key="PROJ-1",
        title="Route item",
        item_type="STORY",
        priority="MEDIUM",
        story_points=3,
        status_id=uuid4(),
        assignee_id=None,
        reporter_id=uuid4(),
        sprint_id=None,
        parent_id=None,
        created_at="2026-01-01T00:00:00Z",
        updated_at="2026-01-01T00:00:00Z",
    )

    def fake_create(db, project_id, schema, creator_id):
        captured.update(project_id=project_id, schema=schema, creator_id=creator_id)
        return response_item

    monkeypatch.setattr(work_item_service, "create_work_item", fake_create)
    app.dependency_overrides[__import__("app.db.session", fromlist=["get_db"]).get_db] = lambda: object()
    project_id = uuid4()
    status_id = uuid4()

    response = TestClient(app).post(
        f"/projects/{project_id}/work-items",
        json={
            "project_id": str(project_id),
            "title": "Route item",
            "item_type": "STORY",
            "priority": "MEDIUM",
            "story_points": 3,
            "status_id": str(status_id),
        },
    )

    assert response.status_code == 201
    assert captured["project_id"] == project_id
    assert captured["creator_id"] is not None


def test_status_route_invokes_service(monkeypatch):
    app = FastAPI()
    app.include_router(router)
    app.dependency_overrides[get_current_user_id] = lambda: uuid4()
    app.dependency_overrides[__import__("app.db.session", fromlist=["get_db"]).get_db] = lambda: object()
    captured = {}
    item = SimpleNamespace(
        id=uuid4(),
        project_id=uuid4(),
        ticket_key="PROJ-1",
        title="Route item",
        item_type="STORY",
        priority="MEDIUM",
        story_points=None,
        status_id=uuid4(),
        assignee_id=None,
        reporter_id=uuid4(),
        sprint_id=None,
        parent_id=None,
        created_at="2026-01-01T00:00:00Z",
        updated_at="2026-01-01T00:00:00Z",
    )

    def fake_transition(db, item_id, target_status, current_user_id):
        captured.update(item_id=item_id, target_status=target_status)
        return item

    monkeypatch.setattr(work_item_service, "transition_status", fake_transition)
    project_id = uuid4()
    item_id = uuid4()

    response = TestClient(app).patch(
        f"/projects/{project_id}/work-items/{item_id}/status",
        json={"status": "IN_PROGRESS"},
    )

    assert response.status_code == 200
    assert captured["item_id"] == item_id
    assert captured["target_status"] == "IN_PROGRESS"


def test_assignment_route_invokes_service(monkeypatch):
    app = FastAPI()
    app.include_router(router)
    app.dependency_overrides[get_current_user_id] = lambda: uuid4()
    app.dependency_overrides[__import__("app.db.session", fromlist=["get_db"]).get_db] = lambda: object()
    captured = {}
    item = SimpleNamespace(
        id=uuid4(),
        project_id=uuid4(),
        ticket_key="PROJ-1",
        title="Route item",
        item_type="STORY",
        priority="MEDIUM",
        story_points=None,
        status_id=uuid4(),
        assignee_id=None,
        reporter_id=uuid4(),
        sprint_id=None,
        parent_id=None,
        created_at="2026-01-01T00:00:00Z",
        updated_at="2026-01-01T00:00:00Z",
    )

    def fake_assign(db, item_id, assignee_id, current_user_id):
        captured.update(item_id=item_id, assignee_id=assignee_id)
        return item

    monkeypatch.setattr(work_item_service, "assign_user", fake_assign)
    project_id = uuid4()
    item_id = uuid4()

    response = TestClient(app).patch(
        f"/projects/{project_id}/work-items/{item_id}/assignment",
        json={"assignee_id": None},
    )

    assert response.status_code == 200
    assert captured["item_id"] == item_id
    assert captured["assignee_id"] is None


def test_domain_error_handler_translates_route_exception(monkeypatch):
    app = FastAPI()
    register_exception_handlers(app)
    app.include_router(router)
    app.dependency_overrides[get_current_user_id] = lambda: uuid4()
    app.dependency_overrides[__import__("app.db.session", fromlist=["get_db"]).get_db] = lambda: object()

    def fake_transition(db, item_id, target_status, current_user_id):
        raise WorkItemNotFoundException(str(item_id))

    monkeypatch.setattr(work_item_service, "transition_status", fake_transition)
    project_id = uuid4()
    item_id = uuid4()

    response = TestClient(app).patch(
        f"/projects/{project_id}/work-items/{item_id}/status",
        json={"status": "DONE"},
    )

    assert response.status_code == 404
    assert response.json()["error"] == "NOT_FOUND"


def test_current_user_dependency_decodes_bearer(monkeypatch):
    user_id = uuid4()

    monkeypatch.setattr(
        "app.api.v1.work_items.AuthService.decode_access_token",
        lambda token: {"sub": str(user_id)},
    )

    assert get_current_user_id(f"Bearer token") == user_id
