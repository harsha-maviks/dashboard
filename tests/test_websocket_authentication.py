import time
from uuid import uuid4

import jwt
import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from starlette.websockets import WebSocketDisconnect

from app.api.v1.websocket import authenticate_websocket_token, router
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


def token(user_id: str = "user-123", email: str = "user@example.com") -> str:
    return jwt.encode(
        {"sub": user_id, "email": email},
        JWT_SECRET_KEY,
        algorithm=JWT_ALGORITHM,
    )


def test_accept_valid_jwt_and_register_project_room(client):
    project_id = uuid4()

    with client.websocket_connect(
        f"/ws/projects/{project_id}/board?token={token()}"
    ):
        assert project_id in ws_manager._rooms
        assert len(ws_manager._rooms[project_id]) == 1


@pytest.mark.parametrize("invalid_token", [None, "not-a-jwt"])
def test_reject_missing_or_invalid_jwt(client, invalid_token):
    project_id = uuid4()
    url = f"/ws/projects/{project_id}/board"
    if invalid_token:
        url += f"?token={invalid_token}"

    with pytest.raises(WebSocketDisconnect) as exc:
        with client.websocket_connect(url):
            pass

    assert exc.value.code == 1008
    assert project_id not in ws_manager._rooms


def test_reject_expired_jwt(client):
    project_id = uuid4()
    expired_token = jwt.encode(
        {"sub": "expired-user", "exp": int(time.time()) - 60},
        JWT_SECRET_KEY,
        algorithm=JWT_ALGORITHM,
    )

    with pytest.raises(WebSocketDisconnect) as exc:
        with client.websocket_connect(
            f"/ws/projects/{project_id}/board?token={expired_token}"
        ):
            pass

    assert exc.value.code == 1008
    assert project_id not in ws_manager._rooms


def test_resolve_authenticated_user_identity():
    identity = authenticate_websocket_token(token("subject-1", "person@example.com"))

    assert identity == {
        "user_id": "subject-1",
        "email": "person@example.com",
    }


def test_notify_peers_when_user_joins(client):
    project_id = uuid4()
    peer_url = f"/ws/projects/{project_id}/board?token={token('peer')}"
    joining_url = f"/ws/projects/{project_id}/board?token={token('joining', 'join@example.com')}"

    with client.websocket_connect(peer_url) as peer_socket:
        with client.websocket_connect(joining_url):
            notification = peer_socket.receive_json()

        assert notification["event"] == "USER_JOINED_BOARD"
        assert notification["project_id"] == str(project_id)
        assert notification["payload"] == {
            "user_id": "joining",
            "email": "join@example.com",
        }
