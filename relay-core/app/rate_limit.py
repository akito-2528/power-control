from __future__ import annotations
from collections import defaultdict, deque
from time import time

class SlidingWindowLimiter:
    def __init__(self, limit: int, window_sec: int):
        self.limit = limit
        self.window_sec = window_sec
        self.events = defaultdict(deque)

    def allow(self, key: str) -> bool:
        now = time()
        q = self.events[key]
        while q and q[0] < now - self.window_sec:
            q.popleft()
        if len(q) >= self.limit:
            return False
        q.append(now)
        return True

auth_limiter = SlidingWindowLimiter(limit=20, window_sec=60)
command_limiter = SlidingWindowLimiter(limit=120, window_sec=60)
