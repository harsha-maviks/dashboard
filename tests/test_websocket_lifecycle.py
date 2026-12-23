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


def test_client_event_is_broadcast_to_peers(client):
    project_id = uuid4()
    sender_url = f"/ws/projects/{project_id}/board?token={token('sender')}"
    peer_url = f"/ws/projects/{project_id}/board?token={token('peer')}"

    with client.websocket_connect(peer_url) as peer:
        with client.websocket_connect(sender_url) as sender:
            peer.receive_json()
            sender.send_json({"event": "BOARD_EVENT", "payload": {"value": 1}})
            assert peer.receive_json()["event"] == "BOARD_EVENT"


def test_ping_returns_pong_without_peer_broadcast(client):
    project_id = uuid4()
    peer_url = f"/ws/projects/{project_id}/board?token={token('peer')}"
    sender_url = f"/ws/projects/{project_id}/board?token={token('sender')}"

    with client.websocket_connect(peer_url) as peer:
        with client.websocket_connect(sender_url) as sender:
            peer.receive_json()
            sender.send_json({"event": "PING"})
            assert sender.receive_json() == {"event": "PONG"}
            peer.send_json({"event": "PROBE"})
            sender.receive_json()


def test_normal_disconnect_removes_socket_and_notifies_peers(client):
    project_id = uuid4()
    peer_url = f"/ws/projects/{project_id}/board?token={token('peer')}"
    leaving_url = f"/ws/projects/{project_id}/board?token={token('leaving')}"

    with client.websocket_connect(peer_url) as peer:
        with client.websocket_connect(leaving_url):
            peer.receive_json()

        left = peer.receive_json()
        assert left["event"] == "USER_LEFT_BOARD"


def test_ping_pong_supports_heartbeat_payload(client):
    project_id = uuid4()
    url = f"/ws/projects/{project_id}/board?token={token('heartbeat')}"

    with client.websocket_connect(url) as websocket:
        websocket.send_json({"event": "PING", "payload": {"interval": 30}})
        assert websocket.receive_json() == {"event": "PONG"}


def test_final_disconnect_removes_project_room(client):
    project_id = uuid4()
    url = f"/ws/projects/{project_id}/board?token={token('only')}"

    with client.websocket_connect(url):
        assert project_id in ws_manager._rooms

    assert project_id not in ws_manager._rooms
