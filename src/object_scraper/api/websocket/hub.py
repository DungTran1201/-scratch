"""Thread-safe FastAPI WebSocket event hub with monotonic sequence IDs."""

from __future__ import annotations

import asyncio
import itertools
import threading
import uuid
from typing import Any

from fastapi import WebSocket

from object_scraper.common.time_utils import utc_now_iso


class WebSocketHub:
    """Broadcasts ordered, deduplicable monitoring events from any thread to WS clients."""

    def __init__(self) -> None:
        self._connections: set[WebSocket] = set()
        self._lock = threading.Lock()
        self._seq = itertools.count(1)
        self._loop: asyncio.AbstractEventLoop | None = None

    def bind_loop(self, loop: asyncio.AbstractEventLoop) -> None:
        """Bind the active FastAPI asyncio event loop for thread-safe scheduling."""
        self._loop = loop

    async def connect(self, websocket: WebSocket) -> None:
        await websocket.accept()
        with self._lock:
            self._connections.add(websocket)

    def disconnect(self, websocket: WebSocket) -> None:
        with self._lock:
            self._connections.discard(websocket)

    def make_event(self, event_type: str, payload: dict[str, Any]) -> dict[str, Any]:
        with self._lock:
            seq = next(self._seq)
        return {
            "event_id": str(uuid.uuid4()),
            "seq": seq,
            "type": event_type,
            "timestamp": utc_now_iso(),
            "payload": payload,
        }

    async def broadcast(self, event_type: str, payload: dict[str, Any]) -> dict[str, Any]:
        message = self.make_event(event_type, payload)
        with self._lock:
            targets = list(self._connections)
        stale: list[WebSocket] = []
        for ws in targets:
            try:
                await ws.send_json(message)
            except Exception:
                stale.append(ws)
        if stale:
            with self._lock:
                for ws in stale:
                    self._connections.discard(ws)
        return message

    def publish_from_thread(self, event_type: str, payload: dict[str, Any]) -> None:
        """Fire-and-forget broadcast callable safely from background worker/browser threads."""
        loop = self._loop
        if loop is None or loop.is_closed():
            return
        with self._lock:
            if not self._connections:
                return
        asyncio.run_coroutine_threadsafe(self.broadcast(event_type, payload), loop)
