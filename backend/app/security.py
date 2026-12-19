"""Small single-process demo protections; no external infrastructure."""
from collections import OrderedDict, deque
from threading import RLock
from time import monotonic
from fastapi import HTTPException

class WindowLimiter:
    def __init__(self, max_keys=4096):
        self.events = OrderedDict()
        self.lock = RLock()
        self.max_keys = max_keys

    def _prune(self, key, seconds):
        now = monotonic()
        bucket = self.events.setdefault(key, deque())
        self.events.move_to_end(key)
        while bucket and bucket[0] <= now - seconds:
            bucket.popleft()
        while len(self.events) > self.max_keys:
            self.events.popitem(last=False)
        return bucket, now

    def check(self, key, limit, seconds, record=False):
        with self.lock:
            bucket, now = self._prune(key, seconds)
            if len(bucket) >= limit:
                raise HTTPException(429, "Too many requests. Please try again later.",
                                    headers={"Retry-After": str(max(1, int(seconds - (now - bucket[0])) + 1))})
            if record:
                bucket.append(now)

    def fail(self, key, seconds):
        with self.lock:
            bucket, now = self._prune(key, seconds)
            bucket.append(now)

    def clear(self, key):
        with self.lock:
            self.events.pop(key, None)

api_limit = WindowLimiter()
login_limit = WindowLimiter()
# Bounded lock array prevents concurrent identical submissions on one demo process.
locks = [RLock() for _ in range(64)]
def user_lock(uid):
    return locks[hash(uid) % len(locks)]
