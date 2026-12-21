# GTU Traffic Manager — Complete System Explanation

## 1. What Problem This Project Solves
On university result day, thousands of students open the result portal at the exact same time. Without traffic protection, repeated refreshes and simultaneous database/server lookups overload the portal, causing slow responses, timeouts, or complete downtime.

**GTU Traffic Manager** acts as a protective traffic-management layer in front of the result lookup backend. It keeps the portal responsive using four coordinated mechanisms:
1. **Rate Limiting (Token Bucket)** — prevents one user/IP from flooding the API.
2. **TTL Caching** — serves repeat lookups for the same enrollment number from memory in milliseconds.
3. **Async FIFO Queue + Background Workers** — absorbs traffic spikes without blocking the web server.
4. **Circuit Breaker** — stops hammering the upstream GTU server if it is down.

---

## 2. High-Level Request Flow (Step-by-Step)

When a user (or faculty member on a phone) enters an enrollment number (e.g. `244510307001`) and clicks **Fetch Result**:

```
User / Phone Browser
   │
   ▼  POST /api/result/  {"enrollment": "244510307001"}
┌──────────────────────────────────────────────────────────┐
│ 1. Request Logging Middleware (app/main.py)              │
│    Logs method, path, status code, latency, client IP    │
└──────────────────────────┬───────────────────────────────┘
                           ▼
┌──────────────────────────────────────────────────────────┐
│ 2. Token Bucket Rate Limiter (app/core/rate_limiter.py)  │
│    - Identifies client IP (via X-Forwarded-For on Render)│
│    - Default: 5 requests per 60 seconds per IP           │
│    - If empty -> returns HTTP 429 + Retry-After header   │
└──────────────────────────┬───────────────────────────────┘
                           ▼ (Allowed)
┌──────────────────────────────────────────────────────────┐
│ 3. Input Validation (Pydantic, app/routers/result.py)  │
│    - Checks enrollment is 10–14 digits (else HTTP 422)   │
└──────────────────────────┬───────────────────────────────┘
                           ▼
┌──────────────────────────────────────────────────────────┐
│ 4. TTL Cache Check (app/core/cache.py)                   │
│    - HIT  -> Returns result immediately (status: cached) │
│    - MISS -> Pushes request into Async Queue             │
└──────────────────────────┬───────────────────────────────┘
                           ▼ (Cache Miss)
┌──────────────────────────────────────────────────────────┐
│ 5. Async Queue & Workers (app/core/queue_manager.py)     │
│    - Returns request_id + queue_position immediately     │
│    - 50 async workers process queue in FIFO order        │
│    - Browser polls GET /api/result/status/{request_id}   │
└──────────────────────────┬───────────────────────────────┘
                           ▼
┌──────────────────────────────────────────────────────────┐
│ 6. Circuit Breaker & Fetcher (app/services/gtu_fetcher)  │
│    - If circuit is OPEN -> fails fast without waiting    │
│    - DEBUG=true  -> reads data/students.json             │
│    - DEBUG=false -> fetches live GTU portal via httpx    │
│    - On success -> stores in TTL Cache for 600 seconds   │
└──────────────────────────────────────────────────────────┘
```

---

## 3. How Each Component Works

### A. Token Bucket Rate Limiter (`app/core/rate_limiter.py`)
- **How it works:** Each client IP is assigned a virtual bucket holding up to `RATE_LIMIT_MAX_REQUESTS` tokens (default `5`). Tokens refill continuously at `capacity / window_seconds` (`5 / 60 = 0.0833` tokens/sec, or 1 token every 12 seconds).
- **Per-IP tracking behind Render:** Render's load balancer forwards the user's real IP in `X-Forwarded-For`. Because `TRUST_PROXY=true` is set in `render.yaml`, `get_client_ip()` reads each phone's own IP so one person getting rate-limited does **not** block other faculty members.
- **HTTP 429 response:** When a client's bucket has `< 1` token, the API returns `HTTP 429 Too Many Requests` with `Retry-After` and `X-RateLimit-*` headers. Once enough seconds pass, tokens refill and the client can make requests again.

### B. In-Memory TTL Cache (`app/core/cache.py`)
- Stores fetched student results in memory for `CACHE_TTL_SECONDS` (`600` seconds = 10 minutes).
- If 500 students or faculty query the same enrollment number within 10 minutes, only the **first** request hits the queue/fetcher; the next 499 return immediately from RAM (`status: "cached"`).
- A background maintenance task in `app/main.py` runs every 5 minutes to evict expired cache entries, old queue records, and stale rate-limit buckets.

### C. Async FIFO Queue (`app/core/queue_manager.py`)
- Uses `asyncio.Queue(maxsize=1000)` and `50` background worker tasks (`MAX_CONCURRENT_FETCHES=50`) controlled by an `asyncio.Semaphore`.
- Instead of making HTTP requests hang while waiting for the upstream server, `POST /api/result/` returns a `request_id` immediately, and the frontend polls `GET /api/result/status/{request_id}` every `250ms` until completed.
- If the queue reaches `1000` pending requests, new requests receive `HTTP 503 Service Unavailable` to protect server memory.

### D. Circuit Breaker (`app/services/gtu_fetcher.py`)
- Monitors consecutive upstream failures (`CIRCUIT_BREAKER_THRESHOLD=5`):
  - **CLOSED:** Normal operation; requests pass through.
  - **OPEN:** After 5 consecutive failures, the circuit opens for `CIRCUIT_BREAKER_COOLDOWN=60` seconds. All requests fail fast immediately and `/api/health/` reports `503 degraded`.
  - **HALF-OPEN:** After 60 seconds, the next request tests whether the upstream server has recovered; on success it returns to **CLOSED**.

---

## 4. Live Demonstration Script (For Faculty / Examiner)

1. **Open the live Render URL** on your laptop and have faculty open it on their phones.
2. **Normal Queue + Cache Demo:**
   - Tap **`244510307001`** (or enter it) and click **Fetch Result**.
   - First click goes through **Queue → Completed** (cache miss).
   - Click **Fetch Result** again for `244510307001` — it returns **instantly from Cache**, and **Cache Hit Rate** updates on the dashboard.
   - Click **Download PDF** to show client-side scorecard PDF generation.
3. **Rate Limiting Demo (Per-Phone Isolation):**
   - Click **Fetch Result** 6 times quickly on one device.
   - Requests 1–5 succeed; the **6th request** is blocked with **HTTP 429 (RATE LIMITED)** and shows the retry timer.
   - Have a faculty member test from **their own phone** at the same time — their requests still succeed because each IP has its own Token Bucket.
4. **Circuit Breaker Demo:**
   - Tap **`999999999999 (Simulate 500)`** 5 times in a row.
   - Watch **Consecutive failures** reach `5/5`, turning the Circuit Breaker **OPEN** and the top status bar red (**degraded**).
   - After 60 seconds of cooldown, it automatically moves to **HALF-OPEN** and recovers on the next valid lookup.

---

## 5. Deployment Architecture (Why Render)
- The app runs as a **single persistent Uvicorn process** (`uvicorn app.main:app --host 0.0.0.0 --port $PORT --workers 1` in `render.yaml` / `Procfile`).
- Running in a single persistent process ensures that the in-memory `TokenBucketLimiter`, `TTLCache`, and `QueueManager` background workers share one consistent state across all connected users.
- For horizontal scaling across multiple servers in production, these in-memory stores can be replaced with **Redis**.
