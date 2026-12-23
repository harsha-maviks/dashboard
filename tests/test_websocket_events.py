from uuid import uuid4

import jwt
import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.api.v1.websocket import router
from app.core.config import JWT_ALGORITHM, JWT_SECRET_KEY
from app.websocket.manager import ws_manager


@pytest.fixture
def client():
    app = FastAPI()
    app.include_router(router)
    ws_manager._rooms.clear()
    with TestClient(app) as test_client:
        yield test_client
    ws_manager._rooms.clear()


def token(user_id: str) -> str:
    return jwt.encode(
        {"sub": user_id, "email": f"{user_id}@example.com"},
        JWT_SECRET_KEY,
        algorithm=JWT_ALGORITHM,
    )


def moved_payload(updated_by: str) -> dict:
    return {
        "work_item_id": "item-1",
        "previous_status": "TODO",
        "new_status": "DONE",
        "new_position": 2,
        "updated_by": updated_by,
    }


def test_broadcast_work_item_move_preserves_payload(client):
    project_id = uuid4()
    peer_url = f"/ws/projects/{project_id}/board?token={token('peer')}"
    sender_url = f"/ws/projects/{project_id}/board?token={token('sender')}"

    with client.websocket_connect(peer_url) as peer:
        with client.websocket_connect(sender_url) as sender:
            peer.receive_json()
            sender.send_json({
                "event": "WORK_ITEM_MOVED",
                "payload": moved_payload("sender"),
            })
            frame = peer.receive_json()

    assert frame["event"] == "WORK_ITEM_MOVED"
    assert frame["project_id"] == str(project_id)
    assert frame["payload"] == moved_payload("sender")


@pytest.mark.parametrize("event", ["WORK_ITEM_MOVED", "WORK_ITEM_UPDATED", "WORK_ITEM_CREATED"])
def test_relay_supported_board_events(client, event):
    project_id = uuid4()
    peer_url = f"/ws/projects/{project_id}/board?token={token('peer')}"
    sender_url = f"/ws/projects/{project_id}/board?token={token('sender')}"
    payload = moved_payload("sender") if event == "WORK_ITEM_MOVED" else {"value": 1}

    with client.websocket_connect(peer_url) as peer:
        with client.websocket_connect(sender_url) as sender:
            peer.receive_json()
            sender.send_json({"event": event, "payload": payload})
            assert peer.receive_json()["event"] == event


def test_malformed_json_reports_error_without_broadcast(client):
    project_id = uuid4()
    peer_url = f"/ws/projects/{project_id}/board?token={token('peer')}"
    sender_url = f"/ws/projects/{project_id}/board?token={token('sender')}"

    with client.websocket_connect(peer_url) as peer:
        with client.websocket_connect(sender_url) as sender:
            peer.receive_json()
            sender.send_text("{not json")
            error = sender.receive_json()

            assert error["event"] == "ERROR_EVENT"
            assert error["payload"]["message"]


@pytest.mark.parametrize(
    ("payload", "code"),
    [
        ({"work_item_id": "item-1"}, "VALIDATION_ERROR"),
        (moved_payload("another-user"), "FORBIDDEN"),
    ],
)
def test_validation_and_authorization_failures(client, payload, code):
    project_id = uuid4()
    url = f"/ws/projects/{project_id}/board?token={token('sender')}"

    with client.websocket_connect(url) as websocket:
        websocket.send_json({
            "event": "WORK_ITEM_MOVED",
            "event_id": "event-123",
            "payload": payload,
        })
        error = websocket.receive_json()

    assert error["event"] == "ERROR_EVENT"
    assert error["payload"]["error_code"] == code
    assert error["payload"]["original_event_id"] == "event-123"


def test_join_and_leave_events_include_identity(client):
    project_id = uuid4()
    peer_url = f"/ws/projects/{project_id}/board?token={token('peer')}"
    leaving_url = f"/ws/projects/{project_id}/board?token={token('leaving')}"

    with client.websocket_connect(peer_url) as peer:
        with client.websocket_connect(leaving_url):
            join = peer.receive_json()
            assert join["event"] == "USER_JOINED_BOARD"
            assert join["payload"]["user_id"] == "leaving"

        leave = peer.receive_json()
        assert leave["event"] == "USER_LEFT_BOARD"
        assert leave["payload"]["user_id"] == "leaving"
