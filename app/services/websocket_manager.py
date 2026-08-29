import json
import logging
from typing import List, Dict, Any
from fastapi import WebSocket

logger = logging.getLogger("omnitrack.websocket")

class WebSocketManager:
    """
    Manages active WebSocket client connections and broadcasts real-time telemetry ticks,
    geofence trigger alerts, and system health metrics.
    """
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
        logger.info(f"WebSocket client connected. Total clients: {len(self.active_connections)}")

    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
            logger.info(f"WebSocket client disconnected. Total clients: {len(self.active_connections)}")

    async def broadcast(self, message_type: str, data: Any):
        if not self.active_connections:
            return
            
        payload = {
            "type": message_type,
            "data": data
        }
        
        json_data = json.dumps(payload, default=str)
        
        disconnected = []
        for connection in self.active_connections:
            try:
                await connection.send_text(json_data)
            except Exception:
                disconnected.append(connection)
                
        for dead_conn in disconnected:
            self.disconnect(dead_conn)

ws_manager = WebSocketManager()
