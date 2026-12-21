import math
import threading
import time
from dataclasses import dataclass
from typing import Callable, Optional

from fastapi import Request

from app.core.config import settings


def get_client_ip(request: Request, trust_proxy: Optional[bool] = None) -> str:
    """
    Extract the client IP address from the incoming request.

    Only honors X-Forwarded-For / X-Real-IP headers when `trust_proxy` is True
    (controlled by `TRUST_PROXY` in configuration). When False, proxy headers
    are ignored so clients cannot spoof them to bypass rate limits.
    """
    use_proxy = settings.TRUST_PROXY if trust_proxy is None else trust_proxy

    if use_proxy:
        forwarded_for = request.headers.get("x-forwarded-for")
        if forwarded_for:
            first_ip = forwarded_for.split(",")[0].strip()
            if first_ip:
                return first_ip

        real_ip = request.headers.get("x-real-ip")
        if real_ip and real_ip.strip():
            return real_ip.strip()

    if request.client and request.client.host:
        return request.client.host

    return "127.0.0.1"


@dataclass
class RateLimitDecision:
    """Outcome of a rate-limit check with standard response metadata."""

    allowed: bool
    limit: int
    remaining: int
    window_seconds: int
    retry_after_seconds: int
    reset_timestamp: int

    def headers(self) -> dict[str, str]:
        hdrs = {
            "X-RateLimit-Limit": str(self.limit),
            "X-RateLimit-Remaining": str(self.remaining),
            "X-RateLimit-Reset": str(self.reset_timestamp),
        }
        if not self.allowed:
            hdrs["Retry-After"] = str(self.retry_after_seconds)
        return hdrs


class TokenBucketLimiter:
    """
    In-memory Token Bucket rate limiter for burst and sustained traffic control.

    Each client IP receives a bucket with `capacity` tokens that refills at
    `capacity / window_seconds` tokens per second. Each allowed request consumes
    1 token. When fewer than 1 token remains, requests are rejected with HTTP 429
    until enough time elapses for at least 1 token to refill.

    Limitations of in-memory storage:
    - State is local to a single Python process. If deployed with multiple
      Uvicorn/Gunicorn workers or multiple server instances behind a load
      balancer, each worker maintains independent buckets. For multi-process or
      distributed deployments, replace the bucket store with a shared Redis
      backend (using atomic Lua scripts or sorted sets).
    """

    def __init__(
        self,
        capacity: int = 5,
        window_seconds: int = 60,
        enabled: bool = True,
        time_func: Optional[Callable[[], float]] = None,
    ):
        if capacity < 1:
            raise ValueError("capacity must be >= 1")
        if window_seconds < 1:
            raise ValueError("window_seconds must be >= 1")

        self.capacity = capacity
        self.window_seconds = window_seconds
        self.refill_rate = capacity / float(window_seconds)
        self.enabled = enabled
        self._time = time_func or time.monotonic
        self._lock = threading.Lock()
        self._buckets: dict[str, dict[str, float]] = {}
        self.blocked_count: int = 0
        self.allowed_count: int = 0

    def configure(
        self,
        capacity: int,
        window_seconds: int,
        enabled: bool = True,
    ) -> None:
        """Reconfigure rate-limit parameters and clear existing buckets."""
        if capacity < 1:
            raise ValueError("capacity must be >= 1")
        if window_seconds < 1:
            raise ValueError("window_seconds must be >= 1")
        with self._lock:
            self.capacity = capacity
            self.window_seconds = window_seconds
            self.refill_rate = capacity / float(window_seconds)
            self.enabled = enabled
            self._buckets.clear()
            self.blocked_count = 0
            self.allowed_count = 0

    def reset(self) -> None:
        """Clear all tracked buckets and counters (useful in tests)."""
        with self._lock:
            self._buckets.clear()
            self.blocked_count = 0
            self.allowed_count = 0

    def _refill_bucket(self, bucket: dict[str, float], now: float) -> None:
        elapsed = max(0.0, now - bucket["last_refill"])
        new_tokens = elapsed * self.refill_rate
        bucket["tokens"] = min(float(self.capacity), bucket["tokens"] + new_tokens)
        bucket["last_refill"] = now

    def check(self, ip: str) -> RateLimitDecision:
        """Evaluate whether `ip` may proceed and consume 1 token if allowed."""
        if not self.enabled:
            return RateLimitDecision(
                allowed=True,
                limit=self.capacity,
                remaining=self.capacity,
                window_seconds=self.window_seconds,
                retry_after_seconds=0,
                reset_timestamp=int(time.time()),
            )

        with self._lock:
            now = self._time()
            bucket = self._buckets.get(ip)
            if bucket is None:
                bucket = {"tokens": float(self.capacity), "last_refill": now}
                self._buckets[ip] = bucket
            else:
                self._refill_bucket(bucket, now)

            if bucket["tokens"] >= 1.0:
                bucket["tokens"] -= 1.0
                self.allowed_count += 1
                remaining = max(0, int(math.floor(bucket["tokens"])))
                seconds_to_full = (
                    (self.capacity - bucket["tokens"]) / self.refill_rate
                    if self.refill_rate > 0
                    else float(self.window_seconds)
                )
                return RateLimitDecision(
                    allowed=True,
                    limit=self.capacity,
                    remaining=remaining,
                    window_seconds=self.window_seconds,
                    retry_after_seconds=0,
                    reset_timestamp=int(time.time() + math.ceil(seconds_to_full)),
                )

            self.blocked_count += 1
            tokens_needed = 1.0 - bucket["tokens"]
            retry_after = max(1, int(math.ceil(tokens_needed / self.refill_rate)))
            seconds_to_full = (self.capacity - bucket["tokens"]) / self.refill_rate
            return RateLimitDecision(
                allowed=False,
                limit=self.capacity,
                remaining=0,
                window_seconds=self.window_seconds,
                retry_after_seconds=retry_after,
                reset_timestamp=int(time.time() + math.ceil(seconds_to_full)),
            )

    def is_allowed(self, ip: str) -> bool:
        """Convenience boolean wrapper around `check(ip)`."""
        return self.check(ip).allowed

    def tokens_remaining(self, ip: str) -> float:
        """Return the current token balance for `ip`."""
        with self._lock:
            now = self._time()
            bucket = self._buckets.get(ip)
            if bucket is None:
                return float(self.capacity)
            self._refill_bucket(bucket, now)
            return round(bucket["tokens"], 2)

    def cleanup_stale_buckets(self, max_idle_seconds: int = 3600) -> int:
        """Evict buckets that have been idle longer than `max_idle_seconds`."""
        with self._lock:
            now = self._time()
            stale = [
                ip
                for ip, bucket in self._buckets.items()
                if (now - bucket["last_refill"]) > max_idle_seconds
            ]
            for ip in stale:
                del self._buckets[ip]
            return len(stale)

    def stats(self) -> dict:
        with self._lock:
            total = self.allowed_count + self.blocked_count
            return {
                "enabled": self.enabled,
                "limit": self.capacity,
                "window_seconds": self.window_seconds,
                "total_ips_tracked": len(self._buckets),
                "total_allowed": self.allowed_count,
                "total_blocked": self.blocked_count,
                "block_rate_percent": round(
                    (self.blocked_count / max(1, total)) * 100, 1
                ),
            }


# Singleton shared across the application
token_bucket = TokenBucketLimiter(
    capacity=settings.RATE_LIMIT_MAX_REQUESTS or settings.RATE_LIMIT_PER_MINUTE,
    window_seconds=settings.RATE_LIMIT_WINDOW_SECONDS,
    enabled=settings.RATE_LIMIT_ENABLED,
)
