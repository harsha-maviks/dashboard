import asyncio
import json
import logging
from typing import Dict, Optional, Set
from uuid import UUID

from fastapi import WebSocket


logger = logging.getLogger("scrum_system.websocket")


class ConnectionManager:
    """Manage active WebSocket connections grouped by project room."""

    def __init__(self) -> None:
        self._rooms: Dict[UUID, Set[WebSocket]] = {}
        self._lock = asyncio.Lock()

    async def connect(self, project_id: UUID, websocket: WebSocket) -> None:
        await websocket.accept()
        async with self._lock:
            room = self._rooms.setdefault(project_id, set())
            room.add(websocket)
            client_host = websocket.client.host if websocket.client else "unknown"
            logger.info(
                "WebSocket connected: %s added to room %s. Total clients in room: %s",
                client_host,
                project_id,
                len(room),
            )

    async def disconnect(self, project_id: UUID, websocket: WebSocket) -> None:
        async with self._lock:
            room = self._rooms.get(project_id)
            if room is None:
                return

            room.discard(websocket)
            logger.info(
                "WebSocket disconnected from room %s. Remaining clients: %s",
                project_id,
                len(room),
            )
            if not room:
                del self._rooms[project_id]
                logger.info(
                    "Room %s cleaned up as it has no active connections.",
                    project_id,
                )

    async def broadcast_to_room(
        self,
        project_id: UUID,
        message: dict,
        sender_socket: Optional[WebSocket] = None,
    ) -> None:
        try:
            payload = json.dumps(message)
        except (TypeError, ValueError) as exc:
            logger.warning("Failed to serialize WebSocket broadcast payload: %s", exc)
            return

        async with self._lock:
            sockets = list(self._rooms.get(project_id, set()))

        stale_sockets = []
        for socket in sockets:
            if socket is sender_socket:
                continue
            try:
                await socket.send_text(payload)
            except Exception as exc:
                logger.warning("Failed to send message over socket: %s", exc)
                stale_sockets.append(socket)

        if stale_sockets:
            async with self._lock:
                room = self._rooms.get(project_id)
                if room is not None:
                    for socket in stale_sockets:
                        room.discard(socket)
                    if not room:
                        del self._rooms[project_id]


ws_manager = ConnectionManager()
