from __future__ import annotations
from .wol import wake
from .status import build_status

async def handle_command(cfg: dict, msg: dict) -> dict:
    action = msg["action"]

    if action == "wake":
        wake(cfg)
        return {
            "type": "result",
            "request_id": msg["request_id"],
            "node": cfg["node"]["device_id"],
            "ok": True,
            "message": "wake sent",
            "data": {"mac": cfg["wol"]["mac"], "broadcast_ip": cfg["wol"]["broadcast_ip"]},
        }

    if action == "status":
        st = build_status(cfg)
        st["origin"] = msg["origin"]
        return st

    return {
        "type": "result",
        "request_id": msg["request_id"],
        "node": cfg["node"]["device_id"],
        "ok": False,
        "message": f"unsupported action: {action}",
        "data": {},
    }
