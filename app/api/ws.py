from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from app.services.websocket_manager import ws_manager

ws_router = APIRouter()

@ws_router.websocket("/ws/live")
async def live_stream(websocket: WebSocket):
    """
    Bidirectional WebSocket endpoint providing live telemetry ticks, 
    geofence triggers, and system metrics to map clients.
    """
    await ws_manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_text()
            if data == "ping":
                await websocket.send_text('{"type": "pong"}')
    except WebSocketDisconnect:
        ws_manager.disconnect(websocket)
    except Exception:
        ws_manager.disconnect(websocket)
