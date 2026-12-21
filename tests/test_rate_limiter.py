import unittest
from types import SimpleNamespace

from app.core.rate_limiter import TokenBucketLimiter, get_client_ip


class FakeClock:
    def __init__(self, initial: float = 1000.0):
        self.now = initial

    def __call__(self) -> float:
        return self.now

    def advance(self, seconds: float) -> None:
        self.now += seconds


class TestTokenBucketLimiter(unittest.TestCase):
    def test_allows_requests_below_limit(self):
        clock = FakeClock()
        limiter = TokenBucketLimiter(capacity=5, window_seconds=60, time_func=clock)

        for idx in range(5):
            decision = limiter.check("10.0.0.1")
            self.assertTrue(decision.allowed, f"Request {idx + 1} should be allowed")
            self.assertEqual(decision.limit, 5)
            self.assertEqual(decision.remaining, 4 - idx)
            self.assertEqual(decision.retry_after_seconds, 0)

        stats = limiter.stats()
        self.assertEqual(stats["total_allowed"], 5)
        self.assertEqual(stats["total_blocked"], 0)

    def test_blocks_when_limit_exceeded_with_retry_info(self):
        clock = FakeClock()
        limiter = TokenBucketLimiter(capacity=3, window_seconds=30, time_func=clock)

        for _ in range(3):
            self.assertTrue(limiter.check("10.0.0.2").allowed)

        blocked = limiter.check("10.0.0.2")
        self.assertFalse(blocked.allowed)
        self.assertEqual(blocked.remaining, 0)
        self.assertEqual(blocked.limit, 3)
        self.assertEqual(blocked.window_seconds, 30)
        self.assertEqual(blocked.retry_after_seconds, 10)  # 30s / 3 tokens = 10s per token

        headers = blocked.headers()
        self.assertEqual(headers["X-RateLimit-Limit"], "3")
        self.assertEqual(headers["X-RateLimit-Remaining"], "0")
        self.assertEqual(headers["Retry-After"], "10")

    def test_recovers_after_window_resets(self):
        clock = FakeClock()
        limiter = TokenBucketLimiter(capacity=4, window_seconds=20, time_func=clock)

        # Exhaust all 4 tokens
        for _ in range(4):
            self.assertTrue(limiter.check("10.0.0.3").allowed)
        self.assertFalse(limiter.check("10.0.0.3").allowed)

        # Advance 5 seconds -> 1 token refills (4 / 20 * 5 = 1.0)
        clock.advance(5.0)
        self.assertTrue(limiter.check("10.0.0.3").allowed)
        self.assertFalse(limiter.check("10.0.0.3").allowed)

        # Advance full 20-second window -> full capacity restored
        clock.advance(20.0)
        for _ in range(4):
            self.assertTrue(limiter.check("10.0.0.3").allowed)
        self.assertFalse(limiter.check("10.0.0.3").allowed)

    def test_per_ip_isolation(self):
        clock = FakeClock()
        limiter = TokenBucketLimiter(capacity=2, window_seconds=60, time_func=clock)

        self.assertTrue(limiter.check("192.168.1.10").allowed)
        self.assertTrue(limiter.check("192.168.1.10").allowed)
        self.assertFalse(limiter.check("192.168.1.10").allowed)

        # Different IP still has full quota
        self.assertTrue(limiter.check("192.168.1.11").allowed)
        self.assertTrue(limiter.check("192.168.1.11").allowed)

    def test_cleanup_stale_buckets(self):
        clock = FakeClock()
        limiter = TokenBucketLimiter(capacity=2, window_seconds=60, time_func=clock)

        limiter.check("10.0.0.1")
        clock.advance(4000)
        limiter.check("10.0.0.2")

        removed = limiter.cleanup_stale_buckets(max_idle_seconds=3600)
        self.assertEqual(removed, 1)
        self.assertEqual(limiter.stats()["total_ips_tracked"], 1)


class TestClientIPExtraction(unittest.TestCase):
    def _make_request(self, host: str, headers: dict[str, str]):
        return SimpleNamespace(
            client=SimpleNamespace(host=host),
            headers={k.lower(): v for k, v in headers.items()},
        )

    def test_ignores_proxy_headers_when_untrusted(self):
        req = self._make_request("203.0.113.5", {"X-Forwarded-For": "1.2.3.4, 5.6.7.8"})
        self.assertEqual(get_client_ip(req, trust_proxy=False), "203.0.113.5")

    def test_uses_x_forwarded_for_when_trusted(self):
        req = self._make_request("127.0.0.1", {"X-Forwarded-For": "198.51.100.22, 10.0.0.1"})
        self.assertEqual(get_client_ip(req, trust_proxy=True), "198.51.100.22")

    def test_uses_x_real_ip_fallback_when_trusted(self):
        req = self._make_request("127.0.0.1", {"X-Real-IP": "198.51.100.99"})
        self.assertEqual(get_client_ip(req, trust_proxy=True), "198.51.100.99")


if __name__ == "__main__":
    unittest.main()
