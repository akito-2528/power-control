from __future__ import annotations
import platform
import socket
from shared.utils import now_ts

def build_status(cfg: dict) -> dict:
    return {
        "type": "status",
        "node": cfg["node"]["device_id"],
        "role": cfg["node"]["role"],
        "state": "online",
        "last_seen": now_ts(),
        "data": {
            "hostname": socket.gethostname(),
            "platform": platform.platform(),
        },
    }
