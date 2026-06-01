from __future__ import annotations
import base64
import hashlib
import hmac
import secrets
from typing import Dict, Any
from .protocol import canonical_json

def generate_nonce(size: int = 24) -> str:
    return base64.urlsafe_b64encode(secrets.token_bytes(size)).decode("ascii").rstrip("=")

def hmac_sha256(secret: str, message: str) -> str:
    return hmac.new(secret.encode("utf-8"), message.encode("utf-8"), hashlib.sha256).hexdigest()

def compare_digest(a: str, b: str) -> bool:
    return hmac.compare_digest(a, b)

def sign_auth(secret: str, device_id: str, role: str, nonce: str, timestamp: int) -> str:
    msg = f"{device_id}|{role}|{nonce}|{timestamp}"
    return hmac_sha256(secret, msg)

def sign_command(secret: str, command_dict: Dict[str, Any]) -> str:
    data = dict(command_dict)
    data.pop("signature", None)
    return hmac_sha256(secret, canonical_json(data))

def verify_command(secret: str, command_dict: Dict[str, Any]) -> bool:
    expected = sign_command(secret, command_dict)
    return compare_digest(expected, command_dict.get("signature", ""))
