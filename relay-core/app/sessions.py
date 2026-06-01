from __future__ import annotations
from dataclasses import dataclass
from typing import Dict, Optional
from shared.ids import session_id
from shared.utils import now_ts

@dataclass
class Session:
    session_id: str
    device_id: str
    role: str
    expires_at: int

class SessionStore:
    def __init__(self):
        self.sessions: Dict[str, Session] = {}

    def create(self, device_id: str, role: str, ttl_sec: int) -> Session:
        sess = Session(session_id(), device_id, role, now_ts() + ttl_sec)
        self.sessions[sess.session_id] = sess
        return sess

    def get(self, sid: str) -> Optional[Session]:
        sess = self.sessions.get(sid)
        if not sess:
            return None
        if sess.expires_at < now_ts():
            self.sessions.pop(sid, None)
            return None
        return sess

session_store = SessionStore()
