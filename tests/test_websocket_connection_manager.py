import asyncio
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4

import pytest

from app.websocket.manager import ConnectionManager


def mock_socket():
    socket = MagicMock()
    socket.accept = AsyncMock()
    socket.send_text = AsyncMock()
    socket.client = SimpleNamespace(host="127.0.0.1")
    return socket


@pytest.mark.asyncio
async def test_register_socket_in_project_room():
    manager = ConnectionManager()
    project_id = uuid4()
    first_socket = mock_socket()
    second_socket = mock_socket()

    await manager.connect(project_id, first_socket)
    await manager.connect(project_id, second_socket)

    first_socket.accept.assert_awaited_once()
    second_socket.accept.assert_awaited_once()
    assert manager._rooms[project_id] == {first_socket, second_socket}


@pytest.mark.asyncio
async def test_remove_socket_cleanly():
    manager = ConnectionManager()
    project_id = uuid4()
    first_socket = mock_socket()
    second_socket = mock_socket()
    await manager.connect(project_id, first_socket)
    await manager.connect(project_id, second_socket)

    await manager.disconnect(project_id, first_socket)
    assert manager._rooms[project_id] == {second_socket}

    await manager.disconnect(project_id, second_socket)
    assert project_id not in manager._rooms


@pytest.mark.asyncio
async def test_broadcast_reaches_peers_and_excludes_sender():
    manager = ConnectionManager()
    project_id = uuid4()
    sender = mock_socket()
    peer = mock_socket()
    await manager.connect(project_id, sender)
    await manager.connect(project_id, peer)

    await manager.broadcast_to_room(project_id, {"event": "TEST"}, sender)

    sender.send_text.assert_not_awaited()
    peer.send_text.assert_awaited_once_with('{"event": "TEST"}')


@pytest.mark.asyncio
async def test_broadcast_removes_stale_socket(caplog):
    manager = ConnectionManager()
    project_id = uuid4()
    stale_socket = mock_socket()
    stale_socket.send_text.side_effect = RuntimeError("closed")
    healthy_socket = mock_socket()
    await manager.connect(project_id, stale_socket)
    await manager.connect(project_id, healthy_socket)

    await manager.broadcast_to_room(project_id, {"event": "TEST"})

    assert stale_socket not in manager._rooms[project_id]
    assert manager._rooms[project_id] == {healthy_socket}
    healthy_socket.send_text.assert_awaited_once()
    assert "Failed to send message over socket" in caplog.text


@pytest.mark.asyncio
async def test_concurrent_room_mutations_are_serialized():
    manager = ConnectionManager()
    project_id = uuid4()
    sockets = [mock_socket() for _ in range(10)]

    await asyncio.gather(*(manager.connect(project_id, socket) for socket in sockets))
    await asyncio.gather(*(manager.disconnect(project_id, socket) for socket in sockets))

    assert project_id not in manager._rooms
