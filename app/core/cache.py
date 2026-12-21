import time
from typing import Optional, Any
from app.core.config import settings


class TTLCache:
    """
    In-memory cache with Time-To-Live (TTL) expiry.
    Each result is stored with a timestamp; if TTL has passed, 
    the entry is treated as expired and removed.
    """

    def __init__(self, ttl_seconds: int = settings.CACHE_TTL_SECONDS):
        self._store: dict[str, dict] = {}  # { key: {"value": ..., "expires_at": float} }
        self.ttl = ttl_seconds
        self.hits = 0
        self.misses = 0

    def get(self, key: str, count_stats: bool = True) -> Optional[Any]:
        """Retrieve a cached value. Returns None if missing or expired."""
        entry = self._store.get(key)
        if not entry:
            if count_stats:
                self.misses += 1
            return None

        if time.time() > entry["expires_at"]:
            # Entry has expired — evict it
            del self._store[key]
            if count_stats:
                self.misses += 1
            return None

        if count_stats:
            self.hits += 1
        return entry["value"]

    def set(self, key: str, value: Any) -> None:
        """Store a value with a TTL expiry timestamp."""
        self._store[key] = {
            "value": value,
            "expires_at": time.time() + self.ttl,
            "cached_at": time.time(),
        }

    def delete(self, key: str) -> bool:
        """Remove a key manually. Returns True if it existed."""
        if key in self._store:
            del self._store[key]
            return True
        return False

    def exists(self, key: str) -> bool:
        """Check if a non-expired key exists without skewing hit/miss stats."""
        return self.get(key, count_stats=False) is not None

    def clear(self) -> int:
        """Clear all entries. Returns count removed."""
        count = len(self._store)
        self._store.clear()
        return count

    def evict_expired(self) -> int:
        """Remove all expired entries. Call periodically to free memory."""
        now = time.time()
        expired_keys = [k for k, v in self._store.items() if now > v["expires_at"]]
        for key in expired_keys:
            del self._store[key]
        return len(expired_keys)

    def stats(self) -> dict:
        """Return cache health statistics."""
        now = time.time()
        active = sum(1 for v in self._store.values() if now <= v["expires_at"])
        total = self.hits + self.misses
        hit_rate = round((self.hits / total) * 100, 1) if total > 0 else 0.0
        return {
            "total_entries": len(self._store),
            "active_entries": active,
            "expired_entries": len(self._store) - active,
            "cache_hits": self.hits,
            "cache_misses": self.misses,
            "hit_rate_percent": hit_rate,
        }

    def all_values(self) -> list[Any]:
        """Return all active cached values."""
        now = time.time()
        result = []
        for entry in self._store.values():
            if now <= entry["expires_at"]:
                result.append(entry["value"])
        return result


# Singleton cache instance shared across the app
result_cache = TTLCache()
