from __future__ import annotations
from .power import sleep_pc, shutdown_pc, reboot_pc
from .status import build_status

async def handle_command(cfg: dict, msg: dict, speaker) -> dict:
    action = msg["action"]
    power_cfg = cfg.get("power", {})

    if action == "beep_test":
        speaker.test()
        return {
            "type": "result",
            "request_id": msg["request_id"],
            "node": cfg["node"]["device_id"],
            "ok": True,
            "message": "beep test done",
            "data": {},
        }

    if action == "status":
        st = build_status(cfg)
        st["origin"] = msg["origin"]
        return st

    if action == "sleep":
        if not power_cfg.get("allow_sleep", True):
            return {"type": "result", "request_id": msg["request_id"], "node": cfg["node"]["device_id"], "ok": False, "message": "sleep disabled", "data": {}}
        speaker.suspend()
        sleep_pc()
        return {
            "type": "result",
            "request_id": msg["request_id"],
            "node": cfg["node"]["device_id"],
            "ok": True,
            "message": "sleep requested",
            "data": {},
        }

    if action == "shutdown":
        if not power_cfg.get("allow_shutdown", True):
            return {"type": "result", "request_id": msg["request_id"], "node": cfg["node"]["device_id"], "ok": False, "message": "shutdown disabled", "data": {}}
        speaker.shutdown()
        shutdown_pc()
        return {
            "type": "result",
            "request_id": msg["request_id"],
            "node": cfg["node"]["device_id"],
            "ok": True,
            "message": "shutdown requested",
            "data": {},
        }

    if action == "reboot":
        if not power_cfg.get("allow_reboot", True):
            return {"type": "result", "request_id": msg["request_id"], "node": cfg["node"]["device_id"], "ok": False, "message": "reboot disabled", "data": {}}
        speaker.reboot()
        reboot_pc()
        return {
            "type": "result",
            "request_id": msg["request_id"],
            "node": cfg["node"]["device_id"],
            "ok": True,
            "message": "reboot requested",
            "data": {},
        }

    return {
        "type": "result",
        "request_id": msg["request_id"],
        "node": cfg["node"]["device_id"],
        "ok": False,
        "message": f"unsupported action: {action}",
        "data": {},
    }
