# GTU Traffic Manager — External Viva Preparation Guide

## 1. Project Objective
On university result days, thousands of students query the result portal simultaneously, causing server overload, timeouts, and crashes. **GTU Traffic Manager** sits as a protective traffic-management layer in front of the result portal. It smooths traffic spikes using **rate limiting**, avoids duplicate upstream calls using **TTL caching**, absorbs bursts with an **async FIFO queue**, and prevents cascading failures using a **circuit breaker**.

---

## 2. Tech Stack
- **Backend Framework:** FastAPI (`0.111.0`) on ASGI (`uvicorn`)
- **Validation & Settings:** Pydantic v2 + `pydantic-settings` (`.env` configuration)
- **HTTP Client & HTML Parser:** `httpx` (async) + `BeautifulSoup4`
- **Frontend:** Vanilla HTML/CSS/JavaScript (`frontend/index.html`) + `jsPDF` (client-side PDF export)
- **Testing:** Python `unittest` + FastAPI `TestClient`

---

## 3. Architecture & Data Flow
1. **Client Request (`POST /api/result/`)** arrives at FastAPI.
2. **Request Logging Middleware** (`app/main.py`) records method, path, status code, latency (ms), and client IP.
3. **Rate Limiter (`TokenBucketLimiter`)** checks the client IP's token bucket:
   - If empty (`tokens < 1`), returns **HTTP 429** with `Retry-After` and `X-RateLimit-*` headers.
   - If allowed, consumes 1 token and proceeds.
4. **TTL Cache (`TTLCache`)** checks if the enrollment result is already cached:
   - **Cache Hit:** Returns the result immediately (`status: "cached"`).
   - **Cache Miss:** Enqueues a `QueuedRequest` in `QueueManager`.
5. **Async Queue & Workers (`QueueManager`)**:
   - Returns `request_id` and `queue_position` immediately (`status: "queued"`).
   - Background worker tasks (`MAX_CONCURRENT_FETCHES=50`, bounded by `asyncio.Semaphore`) dequeue requests in FIFO order, re-check cache, and call `fetch_result()`.
   - Client polls `GET /api/result/status/{request_id}` until `completed` or `failed`.
6. **Circuit Breaker & Fetcher (`app/services/gtu_fetcher.py`)**:
   - In `DEBUG=true`, reads from `data/students.json` (and simulates HTTP 500 for `999999999999`).
   - In `DEBUG=false`, scrapes `GTU_BASE_URL/result.aspx` via `httpx`.
   - Tracks consecutive upstream failures; after `CIRCUIT_BREAKER_THRESHOLD` (5), opens for `CIRCUIT_BREAKER_COOLDOWN` (60s), failing fast until `half-open`.

---

## 4. Data Storage
- **Static Demo Dataset:** `data/students.json` (JSON file of sample student records used when `DEBUG=true`).
- **Runtime State (In-Memory):**
  - `TTLCache._store`: Python `dict` mapping `enrollment -> {value, expires_at, cached_at}`.
  - `QueueManager._queue` & `_requests`: `asyncio.Queue` + `dict` of `request_id -> QueuedRequest`.
  - `TokenBucketLimiter._buckets`: `dict` mapping `client_ip -> {tokens, last_refill}`.
  - Periodic background task in `app/main.py` (`_cleanup_loop`, every 5 min) evicts expired cache entries, old completed requests, and stale rate-limit buckets.

---

## 5. API Endpoints Summary
- `GET /`: Serves the live monitoring & testing dashboard (`frontend/index.html`).
- `POST /api/result/`: Rate-limited endpoint to submit an enrollment number (`10–14` digits).
- `GET /api/result/status/{request_id}`: Polls queue status (`queued`, `processing`, `completed`, `failed`).
- `GET /api/cache/{enrollment}`: Checks if an enrollment result is currently cached.
- `DELETE /api/cache/{enrollment}`: Clears a specific cached entry.
- `GET /api/stats/`: Returns live metrics for queue, cache, rate limiter, and circuit breaker.
- `GET /api/health/`: Returns `200` (`healthy`/`busy`) or `503` (`overloaded`/`degraded` when circuit is open).

---

## 6. Rate Limiting Deep Dive
### Algorithm: Token Bucket
- Each client IP gets a bucket of `capacity` tokens (`RATE_LIMIT_MAX_REQUESTS`, default `5`).
- Tokens refill continuously at:
  $$\text{refill\_rate} = \frac{\text{RATE\_LIMIT\_MAX\_REQUESTS}}{\text{RATE\_LIMIT\_WINDOW\_SECONDS}}$$
  (default: $5 / 60 \approx 0.0833$ tokens/sec, i.e., 1 token every 12 seconds).
- **Why Token Bucket?** It allows short bursts (up to `capacity` requests) while enforcing a steady-state average rate, and recovers smoothly as time elapses.

### Client Identification & Reverse Proxies
- Implemented in `get_client_ip()` (`app/core/rate_limiter.py`).
- When `TRUST_PROXY=false` (default): uses `request.client.host` and ignores `X-Forwarded-For` / `X-Real-IP` so clients cannot spoof headers to bypass limits.
- When `TRUST_PROXY=true`: reads the first IP in `X-Forwarded-For` (or `X-Real-IP`) for deployments behind Nginx/Cloudflare/load balancers.

### HTTP 429 Response & Headers
- Both 200 and 429 responses include:
  - `X-RateLimit-Limit`
  - `X-RateLimit-Remaining`
  - `X-RateLimit-Reset`
- Blocked (429) responses also include `Retry-After: <seconds>` and JSON:
  ```json
  {
    "detail": {
      "error": "Rate limit exceeded. Too many requests.",
      "limit": 5,
      "window_seconds": 60,
      "retry_after_seconds": 12
    }
  }
  ```

### Testing Method
- Unit tests (`tests/test_rate_limiter.py`) use a deterministic `FakeClock` to test below-limit requests, 429 blocking, partial/full window recovery, per-IP isolation, and proxy header trust.
- Integration tests (`tests/test_api.py`) use FastAPI `TestClient` to verify HTTP status codes, headers, window reset recovery, queue-to-cache lifecycle, validation (`422`), and circuit breaker tripping (`503`).

### Limitations & Improvements
- **In-Memory Limitation:** State is stored in-process. If run with multiple Uvicorn/Gunicorn workers (`--workers 4`) or multiple servers, each process has its own buckets, cache, and queue.
- **Production Improvements:**
  1. Replace in-memory `TokenBucketLimiter` and `TTLCache` with **Redis** (atomic Lua scripts for token bucket).
  2. Replace `asyncio.Queue` with a distributed broker (e.g., **Redis Streams / Celery / RQ**) for multi-worker processing.
  3. Add authentication/API keys if administrative endpoints (like `DELETE /api/cache/{enrollment}`) are exposed publicly.

---

## 7. Likely Viva Questions & Answers

**Q1. What problem does this project solve?**  
It protects the GTU result server from crashing under heavy result-day traffic by rate-limiting abusive clients, serving repeat queries from cache, queuing excess requests, and failing fast if the upstream server goes down.

**Q2. Why did you use a Token Bucket instead of a Fixed Window rate limiter?**  
Fixed Window suffers from boundary bursts (a user can send 5 requests at 00:59 and 5 more at 01:01 — 10 requests in 2 seconds). Token Bucket enforces a smooth refill rate while still allowing legitimate short bursts up to the bucket capacity.

**Q3. How do you handle clients behind a reverse proxy like Nginx?**  
By default (`TRUST_PROXY=false`), proxy headers are ignored to prevent IP spoofing. When deployed behind a trusted proxy, setting `TRUST_PROXY=true` instructs `get_client_ip()` to extract the real client IP from `X-Forwarded-For` or `X-Real-IP`.

**Q4. Why are `/api/stats/` and `/api/health/` not rate-limited at 5 req/min?**  
The live dashboard polls `/api/stats/` and `/api/health/` every 2 seconds (30 req/min). Rate-limiting them at 5 req/min would break the monitoring UI. Only the expensive result-submission endpoint (`POST /api/result/`) is strictly rate-limited.

**Q5. What happens when the Circuit Breaker opens?**  
After 5 consecutive upstream failures (`CIRCUIT_BREAKER_THRESHOLD=5`), the circuit transitions to `open`. All fetches fail immediately without calling GTU, and `/api/health/` returns HTTP 503 (`degraded`). After 60 seconds (`CIRCUIT_BREAKER_COOLDOWN`), it moves to `half-open` to test if the upstream server has recovered.

**Q6. What happens if you scale this app to 4 Uvicorn workers?**  
Because the current rate limiter, cache, and queue are in-memory, each worker would have separate state (a client could get `5 × 4 = 20` requests/min). To scale horizontally, those stores should be moved to a shared Redis instance.
