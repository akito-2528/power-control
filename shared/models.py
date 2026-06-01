from __future__ import annotations
from dataclasses import dataclass, field, asdict
from typing import Any, Dict, Optional

@dataclass
class HelloMessage:
    type: str
    device_id: str
    role: str
    version: str
    timestamp: int

@dataclass
class ChallengeMessage:
    type: str
    nonce: str
    server_time: int

@dataclass
class AuthMessage:
    type: str
    device_id: str
    role: str
    timestamp: int
    signature: str

@dataclass
class AuthOkMessage:
    type: str
    session_id: str
    session_expires_at: int

@dataclass
class CommandMessage:
    type: str
    request_id: str
    origin: str
    target: str
    action: str
    issued_at: int
    expires_at: int
    payload: Dict[str, Any] = field(default_factory=dict)
    signature: str = ""

@dataclass
class ResultMessage:
    type: str
    request_id: str
    node: str
    ok: bool
    message: str
    data: Dict[str, Any] = field(default_factory=dict)

@dataclass
class StatusMessage:
    type: str
    node: str
    role: str
    state: str
    last_seen: int
    data: Dict[str, Any] = field(default_factory=dict)

@dataclass
class ErrorMessage:
    type: str
    message: str
    code: str = "error"

def to_dict(obj) -> Dict[str, Any]:
    return asdict(obj)
