"""
Thread-safe in-memory TTL (Time-To-Live) cache.
Avoids redundant Overpass API round-trips for repeated spatial queries.
"""
import time
from threading import Lock
from typing import Any, Callable, Hashable


class TTLCache:
    def __init__(self) -> None:
        self._store: dict[Hashable, tuple[float, Any]] = {}
        self._lock = Lock()

    def get(self, key: Hashable) -> Any | None:
        with self._lock:
            entry = self._store.get(key)
            if entry is None:
                return None
            expires_at, value = entry
            if time.monotonic() > expires_at:
                del self._store[key]
                return None
            return value

    def set(self, key: Hashable, value: Any, ttl_seconds: int) -> None:
        with self._lock:
            self._store[key] = (time.monotonic() + ttl_seconds, value)

    def get_or_set(self, key: Hashable, ttl_seconds: int, factory: Callable[[], Any]) -> Any:
        """Return the cached value, or compute and store it via `factory` if missing or expired."""
        cached = self.get(key)
        if cached is not None:
            return cached
        value = factory()
        self.set(key, value, ttl_seconds)
        return value

    def clear(self) -> None:
        with self._lock:
            self._store.clear()


# Global shared cache singletons
geo_market_cache = TTLCache()
competitor_cache = TTLCache()
