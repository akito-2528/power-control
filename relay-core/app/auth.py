from __future__ import annotations
from typing import Dict, Tuple
from shared.crypto import generate_nonce, sign_auth, compare_digest
from shared.utils import now_ts
from .settings import allowed_devices, replay_window_sec, session_ttl_sec
from .sessions import session_store

_nonce_cache: Dict[str, str] = {}

def get_device(device_id: str, role: str):
    for item in allowed_devices.get("devices", []):
        if item["device_id"] == device_id and item["role"] == role and item.get("enabled", True):
            return item
    return None

def issue_challenge(device_id: str) -> Dict[str, object]:
    nonce = generate_nonce()
    _nonce_cache[device_id] = nonce
    return {"type": "challenge", "nonce": nonce, "server_time": now_ts()}

def verify_auth(device_id: str, role: str, timestamp: int, signature: str) -> Tuple[bool, str]:
    device = get_device(device_id, role)
    if not device:
        return False, "unknown_device"
    nonce = _nonce_cache.get(device_id)
    if not nonce:
        return False, "missing_nonce"
    expected = sign_auth(device["static_secret"], device_id, role, nonce, timestamp)
    if not compare_digest(expected, signature):
        return False, "bad_signature"
    if abs(now_ts() - int(timestamp)) > replay_window_sec():
        return False, "stale_timestamp"
    return True, ""

def create_session(device_id: str, role: str):
    return session_store.create(device_id, role, session_ttl_sec())

def get_secret(device_id: str, role: str) -> str:
    device = get_device(device_id, role)
    return device["static_secret"]
