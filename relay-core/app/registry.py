from __future__ import annotations
from dataclasses import dataclass
from typing import Dict, Optional
from fastapi import WebSocket
from shared.utils import now_ts

@dataclass
class ConnectionInfo:
    device_id: str
    role: str
    websocket: WebSocket
    session_id: str
    last_seen: int

class Registry:
    def __init__(self):
        self.by_device: Dict[str, ConnectionInfo] = {}

    def add(self, conn: ConnectionInfo) -> None:
        self.by_device[conn.device_id] = conn

    def remove(self, device_id: str) -> None:
        self.by_device.pop(device_id, None)

    def get(self, device_id: str) -> Optional[ConnectionInfo]:
        return self.by_device.get(device_id)

    def update_seen(self, device_id: str) -> None:
        if device_id in self.by_device:
            self.by_device[device_id].last_seen = now_ts()

    def all_statuses(self):
        return {
            device_id: {
                "role": info.role,
                "last_seen": info.last_seen,
                "online": True,
            }
            for device_id, info in self.by_device.items()
        }

registry = Registry()
