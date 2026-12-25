"""WebSocket connection manager with race-free replay-to-live handoff.

Designed with a clean publish interface so a Redis Pub/Sub backend can be
swapped in for horizontal scaling across multiple Uvicorn workers/instances.
"""

import asyncio
import logging
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

from fastapi import WebSocket

logger = logging.getLogger(__name__)


@dataclass
class _ClientSlot:
    """Tracks a single WebSocket client and its replay buffer."""

    websocket: WebSocket
    replaying: bool = True
    last_sent_seq: int = 0
    buffer: List[Dict[str, Any]] = field(default_factory=list)


class ConnectionManager:
    """Manages per-match WebSocket connections and ordered event delivery."""

    def __init__(self) -> None:
        self._rooms: Dict[str, List[_ClientSlot]] = {}
        self._lock = asyncio.Lock()

    async def register_for_replay(self, match_id: str, websocket: WebSocket, since_seq: int) -> _ClientSlot:
        """Accept and register a client in replay mode before querying missed balls."""
        await websocket.accept()
        slot = _ClientSlot(websocket=websocket, replaying=True, last_sent_seq=since_seq)
        async with self._lock:
            self._rooms.setdefault(match_id, []).append(slot)
        logger.info("WebSocket connected: match=%s since=%s", match_id, since_seq)
        return slot

    async def complete_replay(self, match_id: str, slot: _ClientSlot, replayed_balls: List[Dict[str, Any]]) -> None:
        """Send all replayed balls, then atomically flush buffered live events and switch to live mode."""
        for payload in replayed_balls:
            seq = int(payload.get("seq", 0))
            if seq > slot.last_sent_seq:
                await slot.websocket.send_json(payload)
                slot.last_sent_seq = seq

        async with self._lock:
            buffered = list(slot.buffer)
            slot.buffer.clear()
            slot.replaying = False

        for payload in buffered:
            msg_type = payload.get("type")
            if msg_type == "ball":
                seq = int(payload.get("seq", 0))
                if seq <= slot.last_sent_seq:
                    continue
                slot.last_sent_seq = seq
            await slot.websocket.send_json(payload)

    async def disconnect(self, match_id: str, websocket: WebSocket) -> None:
        """Remove a disconnected WebSocket from its match room."""
        async with self._lock:
            slots = self._rooms.get(match_id, [])
            self._rooms[match_id] = [s for s in slots if s.websocket is not websocket]
            if not self._rooms[match_id]:
                self._rooms.pop(match_id, None)
        logger.info("WebSocket disconnected: match=%s", match_id)

    async def broadcast(self, match_id: str, payload: Dict[str, Any]) -> None:
        """Publish an event to all connected clients in a match room."""
        async with self._lock:
            slots = list(self._rooms.get(match_id, []))
            live_targets: List[_ClientSlot] = []
            for slot in slots:
                if slot.replaying:
                    slot.buffer.append(payload)
                else:
                    live_targets.append(slot)

        async def _send_slot(slot: _ClientSlot) -> Optional[WebSocket]:
            try:
                if payload.get("type") == "ball":
                    seq = int(payload.get("seq", 0))
                    if seq <= slot.last_sent_seq:
                        return None
                    slot.last_sent_seq = seq
                await asyncio.wait_for(slot.websocket.send_json(payload), timeout=1.5)
                return None
            except Exception:
                return slot.websocket

        if not live_targets:
            return
        results = await asyncio.gather(*(_send_slot(s) for s in live_targets), return_exceptions=False)
        for ws in results:
            if ws is not None:
                await self.disconnect(match_id, ws)

    def active_connection_count(self, match_id: Optional[str] = None) -> int:
        """Return count of active WebSocket connections."""
        if match_id is not None:
            return len(self._rooms.get(match_id, []))
        return sum(len(v) for v in self._rooms.values())


ws_manager = ConnectionManager()
