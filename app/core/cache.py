import asyncio
import time
from typing import Awaitable, Callable, TypeVar

T = TypeVar("T")


class TTLCache:
    """
    Simple async in-memory cache with per-key locking.
    Ensures multiple concurrent requests for the same key
    only trigger one upstream fetch.
    """

    def __init__(self, ttl_seconds: float = 55.0):
        self.ttl = ttl_seconds
        self._store: dict[str, tuple[float, object]] = {}
        self._locks: dict[str, asyncio.Lock] = {}

    def _lock(self, key: str) -> asyncio.Lock:
        if key not in self._locks:
            self._locks[key] = asyncio.Lock()
        return self._locks[key]

    async def get_or_fetch(self, key: str, fetch: Callable[[], Awaitable[T]]) -> T:
        now = time.monotonic()
        hit = self._store.get(key)
        if hit and (now - hit[0]) < self.ttl:
            return hit[1]  # type: ignore

        async with self._lock(key):
            # Re-check after acquiring lock
            hit = self._store.get(key)
            now = time.monotonic()
            if hit and (now - hit[0]) < self.ttl:
                return hit[1]  # type: ignore

            value = await fetch()
            self._store[key] = (time.monotonic(), value)
            return value