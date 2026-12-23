import json
import logging
from typing import Optional
from uuid import UUID

import jwt
from fastapi import APIRouter, Query, WebSocket, WebSocketDisconnect, status
from jwt import InvalidTokenError

from app.core.config import JWT_ALGORITHM, JWT_SECRET_KEY
from app.websocket.manager import ws_manager


logger = logging.getLogger("scrum_system.websocket_router")
router = APIRouter(tags=["WebSocket Real-Time Sync"])


def authenticate_websocket_token(token: Optional[str]) -> Optional[dict]:
    if not token:
        return None

    try:
        payload = jwt.decode(token, JWT_SECRET_KEY, algorithms=[JWT_ALGORITHM])
    except (InvalidTokenError, TypeError, ValueError):
        return None

    user_id = payload.get("sub")
    if not user_id:
        return None
    return {"user_id": str(user_id), "email": payload.get("email")}


@router.websocket("/ws/projects/{project_id}/board")
async def project_board_websocket(
    websocket: WebSocket,
    project_id: UUID,
    token: Optional[str] = Query(default=None),
) -> None:
    user_data = authenticate_websocket_token(token)
    if user_data is None:
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
        return

    websocket.state.user = user_data
    await ws_manager.connect(project_id, websocket)
    await ws_manager.broadcast_to_room(
        project_id=project_id,
        message={
            "event": "USER_JOINED_BOARD",
            "project_id": str(project_id),
            "payload": user_data,
        },
        sender_socket=websocket,
    )

    try:
        while True:
            data_text = await websocket.receive_text()
            try:
                data = json.loads(data_text)
            except json.JSONDecodeError:
                await websocket.send_json(
                    {
                        "event": "ERROR_EVENT",
                        "payload": {"message": "Invalid JSON payload format."},
                    }
                )
                continue

            if not isinstance(data, dict):
                await websocket.send_json(
                    {
                        "event": "ERROR_EVENT",
                        "payload": {"message": "Invalid JSON payload format."},
                    }
                )
                continue

            if data.get("event") == "PING":
                await websocket.send_json({"event": "PONG"})
                continue

            await ws_manager.broadcast_to_room(
                project_id=project_id,
                message=data,
                sender_socket=websocket,
            )
    except WebSocketDisconnect:
        await ws_manager.disconnect(project_id, websocket)
        await ws_manager.broadcast_to_room(
            project_id=project_id,
            message={
                "event": "USER_LEFT_BOARD",
                "project_id": str(project_id),
                "payload": user_data,
            },
        )
