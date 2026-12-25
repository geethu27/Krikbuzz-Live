"""Sliding-window in-memory rate limiter for fan chat."""

import time
from collections import defaultdict, deque
from threading import Lock
from typing import Deque, Dict, Tuple


class SlidingWindowRateLimiter:
    """Enforces max_requests per window_seconds per key (e.g. user_id)."""

    def __init__(self, max_requests: int = 5, window_seconds: float = 10.0) -> None:
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self._hits: Dict[int, Deque[float]] = defaultdict(deque)
        self._lock = Lock()

    def check_and_record(self, user_id: int) -> Tuple[bool, float]:
        """Return (allowed, retry_after_seconds)."""
        now = time.monotonic()
        cutoff = now - self.window_seconds
        with self._lock:
            q = self._hits[user_id]
            while q and q[0] <= cutoff:
                q.popleft()
            if len(q) >= self.max_requests:
                retry_after = max(0.1, round(self.window_seconds - (now - q[0]), 2))
                return False, retry_after
            q.append(now)
            return True, 0.0

    def reset(self) -> None:
        """Clear all recorded timestamps (useful in tests)."""
        with self._lock:
            self._hits.clear()


chat_rate_limiter = SlidingWindowRateLimiter(max_requests=5, window_seconds=10.0)
