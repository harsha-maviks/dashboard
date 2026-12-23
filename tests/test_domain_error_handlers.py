import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.core.error_handlers import register_exception_handlers
from app.core.exceptions import (
    InvalidStateTransitionException,
    PermissionDeniedException,
    ScrumDomainException,
    SprintStateConflictException,
    WorkItemNotFoundException,
)


@pytest.mark.parametrize(
    ("exception", "status_code", "error_code"),
    [
        (WorkItemNotFoundException("item-1"), 404, "NOT_FOUND"),
        (
            InvalidStateTransitionException("REVIEW", "TO_DO", "not allowed"),
            400,
            "INVALID_STATE_TRANSITION",
        ),
        (
            SprintStateConflictException("sprint-1", "already active"),
            409,
            "SPRINT_STATE_CONFLICT",
        ),
        (
            PermissionDeniedException("user-1", "ADMIN", "delete"),
            403,
            "PERMISSION_DENIED",
        ),
    ],
)
def test_known_domain_exception_handler(exception, status_code, error_code):
    app = FastAPI()
    register_exception_handlers(app)

    @app.get("/raise")
    def raise_exception():
        raise exception

    response = TestClient(app).get("/raise")

    assert response.status_code == status_code
    body = response.json()
    assert body["error"] == error_code
    assert body["message"] == exception.message
    assert body["details"] == exception.details


def test_generic_domain_exception_handler():
    app = FastAPI()
    register_exception_handlers(app)
    exception = ScrumDomainException("domain failure", {"field": "name"})

    @app.get("/raise")
    def raise_exception():
        raise exception

    response = TestClient(app).get("/raise")

    assert response.status_code == 400
    assert response.json() == {
        "error": "DOMAIN_ERROR",
        "message": "domain failure",
        "details": {"field": "name"},
    }


def test_application_registration_is_used_by_routes():
    app = FastAPI()
    register_exception_handlers(app)
    register_exception_handlers(app)

    @app.get("/raise")
    def raise_exception():
        raise WorkItemNotFoundException("item-1")

    response = TestClient(app).get("/raise")

    assert app.state.domain_exception_handlers_registered is True
    assert response.status_code == 404
    assert response.json() == {
        "error": "NOT_FOUND",
        "message": "Work item with ID 'item-1' was not found.",
        "details": {"work_item_id": "item-1"},
    }
