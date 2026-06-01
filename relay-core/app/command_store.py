from __future__ import annotations
from typing import Dict, Set
from shared.utils import now_ts

class CommandStore:
    def __init__(self):
        self.pending_origin: Dict[str, str] = {}
        self.seen_ids: Dict[str, int] = {}

    def mark_pending(self, request_id: str, origin: str) -> None:
        self.pending_origin[request_id] = origin
        self.seen_ids[request_id] = now_ts()

    def pop_origin(self, request_id: str):
        return self.pending_origin.pop(request_id, None)

    def seen(self, request_id: str) -> bool:
        return request_id in self.seen_ids

    def cleanup(self, older_than_sec: int = 600) -> None:
        cutoff = now_ts() - older_than_sec
        to_delete = [rid for rid, ts in self.seen_ids.items() if ts < cutoff]
        for rid in to_delete:
            self.seen_ids.pop(rid, None)
            self.pending_origin.pop(rid, None)

command_store = CommandStore()
