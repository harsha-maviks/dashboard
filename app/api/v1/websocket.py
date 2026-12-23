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

SUPPORTED_BOARD_EVENTS = {
    "WORK_ITEM_MOVED",
    "WORK_ITEM_UPDATED",
    "WORK_ITEM_CREATED",
}

WORK_ITEM_MOVED_FIELDS = {
    "work_item_id",
    "previous_status",
    "new_status",
    "new_position",
    "updated_by",
}


def error_event(message: str, error_code: str, original_event_id: Optional[str] = None) -> dict:
    payload = {"message": message}
    frame = {
        "event": "ERROR_EVENT",
        "payload": payload,
    }
    payload["error_code"] = error_code
    if original_event_id is not None:
        payload["original_event_id"] = original_event_id
    return frame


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

            event = data.get("event")
            if event not in SUPPORTED_BOARD_EVENTS:
                await websocket.send_json(
                    error_event(
                        "Unsupported realtime event.",
                        "UNSUPPORTED_EVENT",
                        data.get("event_id"),
                    )
                )
                continue

            payload = data.get("payload")
            if not isinstance(payload, dict):
                await websocket.send_json(
                    error_event(
                        "Event payload must be an object.",
                        "INVALID_PAYLOAD",
                        data.get("event_id"),
                    )
                )
                continue

            if event == "WORK_ITEM_MOVED":
                missing = WORK_ITEM_MOVED_FIELDS - payload.keys()
                if missing:
                    await websocket.send_json(
                        error_event(
                            f"Missing required payload fields: {', '.join(sorted(missing))}.",
                            "VALIDATION_ERROR",
                            data.get("event_id"),
                        )
                    )
                    continue
                if payload["updated_by"] != user_data["user_id"]:
                    await websocket.send_json(
                        error_event(
                            "Authenticated user is not authorized to emit this event.",
                            "FORBIDDEN",
                            data.get("event_id"),
                        )
                    )
                    continue

            relay_frame = {
                "event": event,
                "project_id": str(project_id),
                "payload": payload,
            }
            await ws_manager.broadcast_to_room(
                project_id=project_id,
                message=relay_frame,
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
