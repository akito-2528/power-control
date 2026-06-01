from __future__ import annotations
from fastapi import WebSocket
from shared.protocol import dumps
from shared.utils import now_ts
from .registry import registry
from .audit import audit

async def send_to_device(device_id: str, message: dict) -> bool:
    conn = registry.get(device_id)
    if not conn:
        return False
    await conn.websocket.send_text(dumps(message))
    registry.update_seen(device_id)
    return True

async def send_error(ws: WebSocket, message: str, code: str = "error"):
    await ws.send_json({"type": "error", "message": message, "code": code})

async def broadcast_status():
    payload = {"type": "registry_status", "at": now_ts(), "nodes": registry.all_statuses()}
    for conn in list(registry.by_device.values()):
        try:
            await conn.websocket.send_text(dumps(payload))
        except Exception:
            pass
    audit(f"broadcast_status nodes={list(registry.by_device.keys())}")
