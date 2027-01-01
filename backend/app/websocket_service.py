import asyncio
from threading import Lock

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

router = APIRouter()

_revision = 0
_lock = Lock()


def notify_update():
    """Evidentira promjenu senzorskih podataka."""

    global _revision

    with _lock:
        _revision += 1


def get_revision():

    with _lock:
        return _revision


@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):

    await websocket.accept()

    last_revision = get_revision()

    try:

        await websocket.send_json({
            "type": "connected"
        })

        while True:

            current_revision = get_revision()

            if current_revision != last_revision:

                await websocket.send_json({
                    "type": "telemetry_update",
                    "revision": current_revision
                })

                last_revision = current_revision

            try:

                message = await asyncio.wait_for(
                    websocket.receive(),
                    timeout=0.5
                )

                if message["type"] == "websocket.disconnect":
                    break

            except asyncio.TimeoutError:
                pass

    except (WebSocketDisconnect, OSError):
        pass