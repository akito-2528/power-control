from __future__ import annotations
import os
from pathlib import Path
from shared.config import load_config

BASE_DIR = Path(__file__).resolve().parents[1]
CONFIG_PATH = Path(os.getenv("RELAY_CONFIG_PATH", BASE_DIR / "config" / "relay.yaml"))
ALLOWED_DEVICES_PATH = Path(os.getenv("RELAY_ALLOWED_DEVICES_PATH", BASE_DIR / "config" / "allowed_devices.yaml"))

settings = load_config(CONFIG_PATH)
allowed_devices = load_config(ALLOWED_DEVICES_PATH)

def heartbeat_timeout_sec() -> int:
    return int(settings["server"].get("heartbeat_timeout_sec", 45))

def session_ttl_sec() -> int:
    return int(settings["server"].get("session_ttl_sec", 900))

def replay_window_sec() -> int:
    return int(settings["server"].get("replay_window_sec", 30))
