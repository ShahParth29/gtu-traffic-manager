import time
from collections import defaultdict
from fastapi import Request
from slowapi import Limiter
from slowapi.util import get_remote_address
from app.core.config import settings


# SlowAPI limiter — used as a decorator on route handlers
limiter = Limiter(key_func=get_remote_address)


class TokenBucketLimiter:
    """
    Token Bucket Algorithm for burst traffic control.
    
    Each IP gets a bucket of `capacity` tokens.
    Tokens refill at `refill_rate` tokens/second.
    Each request consumes 1 token.
    If bucket is empty → request is rejected.
    
    This handles burst traffic better than fixed window rate limiting:
    - A student can fire many requests quickly (burst)
    - But is throttled once tokens are exhausted
    - Tokens slowly refill, so occasional retries are allowed
    """

    def __init__(self, capacity: int = 1000, refill_rate: float = 0.0):
        """
        Args:
            capacity: Max tokens per IP (burst limit)
            refill_rate: Tokens added per second (sustain limit)
        """
        self.capacity = capacity
        self.refill_rate = refill_rate
        self._buckets: dict[str, dict] = defaultdict(
            lambda: {"tokens": capacity, "last_refill": time.time()}
        )
        self.blocked_count: int = 0
        self.allowed_count: int = 0

    def _refill(self, bucket: dict) -> None:
        """Add tokens based on elapsed time since last refill."""
        now = time.time()
        elapsed = now - bucket["last_refill"]
        new_tokens = elapsed * self.refill_rate
        bucket["tokens"] = min(self.capacity, bucket["tokens"] + new_tokens)
        bucket["last_refill"] = now

    def is_allowed(self, ip: str) -> bool:
        """Returns True if the IP has tokens remaining, consumes one token."""
        bucket = self._buckets[ip]
        self._refill(bucket)

        if bucket["tokens"] >= 1:
            bucket["tokens"] -= 1
            self.allowed_count += 1
            return True

        self.blocked_count += 1
        return False

    def tokens_remaining(self, ip: str) -> float:
        """How many tokens does this IP have right now?"""
        bucket = self._buckets[ip]
        self._refill(bucket)
        return round(bucket["tokens"], 2)

    def stats(self) -> dict:
        return {
            "total_ips_tracked": len(self._buckets),
            "total_allowed": self.allowed_count,
            "total_blocked": self.blocked_count,
            "block_rate_percent": round(
                (self.blocked_count / max(1, self.allowed_count + self.blocked_count)) * 100, 1
            ),
        }


# Singleton
token_bucket = TokenBucketLimiter(
    capacity=settings.RATE_LIMIT_PER_MINUTE,
    refill_rate=settings.RATE_LIMIT_PER_MINUTE / 60.0  # Convert per-min to per-sec
)
