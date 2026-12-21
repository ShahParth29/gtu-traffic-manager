import time
import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from app.core.cache import result_cache
from app.core.config import settings
from app.core.rate_limiter import token_bucket
from app.main import app
from app.services.gtu_fetcher import circuit_breaker


class TestGTUTrafficManagerAPI(unittest.TestCase):
    def setUp(self):
        result_cache.clear()
        result_cache.hits = 0
        result_cache.misses = 0
        token_bucket.configure(capacity=5, window_seconds=60, enabled=True)
        circuit_breaker.record_success()

    def tearDown(self):
        result_cache.clear()
        token_bucket.configure(
            capacity=settings.RATE_LIMIT_MAX_REQUESTS or settings.RATE_LIMIT_PER_MINUTE,
            window_seconds=settings.RATE_LIMIT_WINDOW_SECONDS,
            enabled=settings.RATE_LIMIT_ENABLED,
        )
        circuit_breaker.record_success()

    def test_health_and_stats_endpoints(self):
        with TestClient(app) as client:
            health = client.get("/api/health/")
            self.assertEqual(health.status_code, 200)
            self.assertEqual(health.json()["status"], "healthy")

            stats = client.get("/api/stats/")
            self.assertEqual(stats.status_code, 200)
            body = stats.json()
            self.assertIn("queue", body)
            self.assertIn("cache", body)
            self.assertIn("rate_limiter", body)
            self.assertIn("circuit_breaker", body)

            root = client.get("/")
            self.assertEqual(root.status_code, 200)

    def test_rate_limit_below_exceeded_and_recovery(self):
        # Use a short 1-second window with limit=2 so recovery can be tested fast
        token_bucket.configure(capacity=2, window_seconds=1, enabled=True)

        with TestClient(app) as client:
            # 1st and 2nd requests succeed
            r1 = client.post("/api/result/", json={"enrollment": "244510307001"})
            self.assertEqual(r1.status_code, 200)
            self.assertEqual(r1.headers.get("X-RateLimit-Limit"), "2")
            self.assertEqual(r1.headers.get("X-RateLimit-Remaining"), "1")

            r2 = client.post("/api/result/", json={"enrollment": "244510307001"})
            self.assertEqual(r2.status_code, 200)
            self.assertEqual(r2.headers.get("X-RateLimit-Remaining"), "0")

            # 3rd request exceeds limit -> HTTP 429
            r3 = client.post("/api/result/", json={"enrollment": "244510307001"})
            self.assertEqual(r3.status_code, 429)
            self.assertIn("Retry-After", r3.headers)
            self.assertEqual(r3.headers.get("X-RateLimit-Remaining"), "0")
            err_detail = r3.json()["detail"]
            self.assertIn("error", err_detail)
            self.assertEqual(err_detail["limit"], 2)
            self.assertEqual(err_detail["window_seconds"], 1)
            self.assertGreaterEqual(err_detail["retry_after_seconds"], 1)

            # Wait for 1-second window to reset
            time.sleep(1.1)

            # Client can make requests again after window expires
            r4 = client.post("/api/result/", json={"enrollment": "244510307001"})
            self.assertEqual(r4.status_code, 200)

    def test_proxy_header_trust_behavior(self):
        token_bucket.configure(capacity=1, window_seconds=60, enabled=True)

        with TestClient(app) as client:
            # When TRUST_PROXY=False, spoofed X-Forwarded-For is ignored
            with patch.object(settings, "TRUST_PROXY", False):
                r1 = client.post(
                    "/api/result/",
                    json={"enrollment": "244510307001"},
                    headers={"X-Forwarded-For": "1.1.1.1"},
                )
                self.assertEqual(r1.status_code, 200)

                r2 = client.post(
                    "/api/result/",
                    json={"enrollment": "244510307001"},
                    headers={"X-Forwarded-For": "2.2.2.2"},
                )
                self.assertEqual(r2.status_code, 429)

            token_bucket.reset()

            # When TRUST_PROXY=True, different X-Forwarded-For IPs have separate buckets
            with patch.object(settings, "TRUST_PROXY", True):
                r3 = client.post(
                    "/api/result/",
                    json={"enrollment": "244510307001"},
                    headers={"X-Forwarded-For": "1.1.1.1"},
                )
                self.assertEqual(r3.status_code, 200)

                r4 = client.post(
                    "/api/result/",
                    json={"enrollment": "244510307001"},
                    headers={"X-Forwarded-For": "2.2.2.2"},
                )
                self.assertEqual(r4.status_code, 200)

    def test_queue_poll_and_cache_lifecycle(self):
        with TestClient(app) as client:
            # Submit valid enrollment -> queued
            res = client.post("/api/result/", json={"enrollment": "244510307001"})
            self.assertEqual(res.status_code, 200)
            payload = res.json()
            self.assertEqual(payload["status"], "queued")
            req_id = payload["request_id"]

            # Poll until completed
            status_data = None
            for _ in range(20):
                poll = client.get(f"/api/result/status/{req_id}")
                self.assertEqual(poll.status_code, 200)
                status_data = poll.json()
                if status_data["status"] == "completed":
                    break
                time.sleep(0.05)

            self.assertIsNotNone(status_data)
            self.assertEqual(status_data["status"], "completed")
            self.assertEqual(status_data["result"]["enrollment"], "244510307001")

            # Cache check endpoint
            cache_get = client.get("/api/cache/244510307001")
            self.assertEqual(cache_get.status_code, 200)
            self.assertTrue(cache_get.json()["cached"])

            # Subsequent POST returns immediate cache hit
            cached_res = client.post("/api/result/", json={"enrollment": "244510307001"})
            self.assertEqual(cached_res.status_code, 200)
            self.assertEqual(cached_res.json()["status"], "cached")

            # Delete cache entry
            cache_del = client.delete("/api/cache/244510307001")
            self.assertEqual(cache_del.status_code, 200)
            self.assertTrue(cache_del.json()["deleted"])

            # Cache miss after deletion
            cache_get_after = client.get("/api/cache/244510307001")
            self.assertEqual(cache_get_after.status_code, 200)
            self.assertFalse(cache_get_after.json()["cached"])

            # Verify cache stats were not double-counted (1 miss + 1 hit = 50.0%)
            stats = client.get("/api/stats/").json()["cache"]
            self.assertEqual(stats["cache_misses"], 1)
            self.assertEqual(stats["cache_hits"], 1)
            self.assertEqual(stats["hit_rate_percent"], 50.0)

    def test_invalid_enrollment_returns_422(self):
        with TestClient(app) as client:
            res = client.post("/api/result/", json={"enrollment": "INVALID"})
            self.assertEqual(res.status_code, 422)

    def test_circuit_breaker_trips_on_simulated_failures(self):
        token_bucket.configure(capacity=20, window_seconds=60, enabled=True)

        with TestClient(app) as client:
            for _ in range(settings.CIRCUIT_BREAKER_THRESHOLD):
                res = client.post("/api/result/", json={"enrollment": "999999999999"})
                self.assertEqual(res.status_code, 200)
                req_id = res.json()["request_id"]
                for _ in range(20):
                    poll = client.get(f"/api/result/status/{req_id}")
                    if poll.json()["status"] == "failed":
                        break
                    time.sleep(0.05)

            health = client.get("/api/health/")
            self.assertEqual(health.status_code, 503)
            self.assertEqual(health.json()["status"], "degraded")
            self.assertEqual(health.json()["circuit_breaker"], "open")


if __name__ == "__main__":
    unittest.main()
