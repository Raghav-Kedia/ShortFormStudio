"""
WebSocket Connection Manager for job progress updates.
"""
import json
import asyncio
from typing import Dict, List, Set, Optional
from fastapi import WebSocket, WebSocketDisconnect
from shorts_engine.models import JobProgressEvent


class ConnectionManager:
    def __init__(self):
        # Map job_id -> Set of active WebSocket connections
        self.active_connections: Dict[str, Set[WebSocket]] = {}
        # Global connection set for clients listening to all job updates
        self.global_connections: Set[WebSocket] = set()
        self._loop: Optional[asyncio.AbstractEventLoop] = None

    def set_loop(self, loop: asyncio.AbstractEventLoop):
        self._loop = loop

    async def connect(self, websocket: WebSocket, job_id: Optional[str] = None):
        await websocket.accept()
        if job_id:
            if job_id not in self.active_connections:
                self.active_connections[job_id] = set()
            self.active_connections[job_id].add(websocket)
        else:
            self.global_connections.add(websocket)

    def disconnect(self, websocket: WebSocket, job_id: Optional[str] = None):
        if job_id and job_id in self.active_connections:
            self.active_connections[job_id].discard(websocket)
            if not self.active_connections[job_id]:
                del self.active_connections[job_id]
        if websocket in self.global_connections:
            self.global_connections.discard(websocket)

    async def broadcast_event(self, event: JobProgressEvent):
        payload = json.dumps(event.model_dump())
        targets: Set[WebSocket] = set()

        if event.job_id in self.active_connections:
            targets.update(self.active_connections[event.job_id])
        targets.update(self.global_connections)

        disconnected: List[WebSocket] = []
        for ws in targets:
            try:
                await ws.send_text(payload)
            except Exception:
                disconnected.append(ws)

        for ws in disconnected:
            self.disconnect(ws, event.job_id)

    def notify_from_thread(self, event: JobProgressEvent):
        """Thread-safe call from background execution threads to push WS events."""
        if self._loop and self._loop.is_running():
            asyncio.run_coroutine_threadsafe(self.broadcast_event(event), self._loop)


ws_manager = ConnectionManager()
