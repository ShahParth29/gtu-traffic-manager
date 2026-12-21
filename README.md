# GTU Traffic Manager

A FastAPI-based traffic management layer for GTU Result day — providing **Token Bucket rate limiting**, **in-memory TTL caching**, an **async FIFO request queue with background workers**, and a **circuit breaker** so high-concurrency student traffic does not overwhelm the upstream result portal.

---

## Quick Start

### 1. Create and activate a virtual environment
```bash
python -m venv venv
# Windows (PowerShell):
venv\Scripts\Activate.ps1
# macOS / Linux:
source venv/bin/activate
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Configure environment variables
Copy `.env.example` to `.env` (already present for local development):
```bash
# Windows (PowerShell):
Copy-Item .env.example .env
# macOS / Linux:
cp .env.example .env
```

### 4. Run the server
```bash
uvicorn app.main:app --reload --port 8000
```

Open:
- Live Dashboard: http://localhost:8000
- Interactive API Docs (Swagger): http://localhost:8000/docs

### 5. Run automated tests
```bash
python -m unittest discover -s tests -v
```

---

## Architecture

```
Student Browser / Client
     │
     ▼
┌──────────────────────────────────────────────────────────┐
│                       FastAPI App                        │
│                                                          │
│  Request Logging Middleware (timing + client IP)         │
│       │                                                  │
│       ▼                                                  │
│  TokenBucketLimiter (POST /api/result/)                  │
│   - Configurable limit & window (default: 5 req / 60s)   │
│   - Returns HTTP 429 + Retry-After + X-RateLimit-*       │
│       │                                                  │
│       ▼                                                  │
│  TTLCache (default: 600s)                                │
│   - HIT  ──▶ return cached result immediately            │
│   - MISS ──▶ enqueue in asyncio.Queue (max 1000)         │
│                 │                                        │
│                 ▼                                        │
│          50 Async Workers (bounded by Semaphore)         │
│                 │                                        │
│                 ▼                                        │
│          CircuitBreaker + GTU Fetcher                    │
│           - DEBUG=true  ──▶ data/students.json           │
│           - DEBUG=false ──▶ live GTU portal              │
└──────────────────────────────────────────────────────────┘
```

---

## Configuration (`.env`)

| Variable | Default | Description |
|----------|---------|-------------|
| `APP_NAME` | `GTU Traffic Manager` | Application title |
| `RATE_LIMIT_MAX_REQUESTS` | `5` | Max requests per client IP per window |
| `RATE_LIMIT_WINDOW_SECONDS` | `60` | Rate-limit time window in seconds |
| `RATE_LIMIT_PER_MINUTE` | `5` | Legacy fallback if `RATE_LIMIT_MAX_REQUESTS` is unset |
| `RATE_LIMIT_ENABLED` | `true` | Enable or disable rate limiting |
| `TRUST_PROXY` | `false` | Set `true` only behind a trusted reverse proxy (`X-Forwarded-For` / `X-Real-IP`) |
| `CACHE_TTL_SECONDS` | `600` | Cache entry lifetime in seconds (10 minutes) |
| `MAX_QUEUE_SIZE` | `1000` | Maximum queued requests before returning HTTP 503 |
| `MAX_CONCURRENT_FETCHES` | `50` | Number of async background queue workers |
| `GTU_BASE_URL` | `https://www.gtu.ac.in` | Upstream GTU portal base URL |
| `DEBUG` | `true` | Use local `data/students.json` mock dataset |
| `CIRCUIT_BREAKER_THRESHOLD` | `5` | Consecutive upstream failures before opening circuit |
| `CIRCUIT_BREAKER_COOLDOWN` | `60` | Seconds before transitioning from `open` to `half-open` |
| `CORS_ORIGINS` | `*` | Comma-separated allowed CORS origins (or `*`) |

> **Multi-process / Multi-server Note:** The built-in `TokenBucketLimiter`, `TTLCache`, and `QueueManager` store state in-memory per Python process. Run with a single Uvicorn worker for local demos (`uvicorn app.main:app --port 8000`). For multi-worker or multi-instance production deployments, replace the in-memory stores with a shared backend such as Redis.

---

## API Endpoints

| Method | Endpoint | Rate Limited | Description |
|--------|----------|--------------|-------------|
| `GET` | `/` | No | Live HTML dashboard |
| `GET` | `/api/` | No | API metadata |
| `POST` | `/api/result/` | **Yes** | Submit enrollment number (`10–14` digits) |
| `GET` | `/api/result/status/{request_id}` | No | Poll queued request status |
| `GET` | `/api/cache/{enrollment}` | No | Check if enrollment is cached |
| `DELETE` | `/api/cache/{enrollment}` | No | Clear cached entry for enrollment |
| `GET` | `/api/stats/` | No | Live queue, cache, rate limiter, and circuit breaker stats |
| `GET` | `/api/health/` | No | System health (`200` healthy/busy, `503` overloaded/degraded) |

---

## Sample Requests & Expected Responses

### 1. Submit an enrollment number (`POST /api/result/`)
```bash
curl -i -X POST http://localhost:8000/api/result/ \
  -H "Content-Type: application/json" \
  -d '{"enrollment": "244510307001"}'
```
**First request (Queue):**
```http
HTTP/1.1 200 OK
X-RateLimit-Limit: 5
X-RateLimit-Remaining: 4
X-RateLimit-Reset: 1700000012
```
```json
{
  "status": "queued",
  "message": "Request queued successfully.",
  "request_id": "A1B2C3D4",
  "queue_position": 1,
  "estimated_wait_seconds": 2
}
```
**Subsequent request within cache TTL (Cache Hit):**
```json
{
  "status": "cached",
  "message": "Result fetched from cache.",
  "enrollment": "244510307001",
  "result": {
    "enrollment": "244510307001",
    "source": "mock",
    "data": {
      "Student Name": "BORANA AKSHAY MUKESHBHAI",
      "Enrollment No": "244510307001",
      "Semester": "4",
      "Branch": "Computer Engineering",
      "SGPA": "7.36",
      "Result": "PASS"
    }
  }
}
```

### 2. Poll queue status (`GET /api/result/status/{request_id}`)
```bash
curl http://localhost:8000/api/result/status/A1B2C3D4
```
```json
{
  "status": "completed",
  "result": { "..." : "..." }
}
```

### 3. Rate Limit Exceeded (`429 Too Many Requests`)
Send 6 requests to `POST /api/result/` within 60 seconds:
```http
HTTP/1.1 429 Too Many Requests
X-RateLimit-Limit: 5
X-RateLimit-Remaining: 0
X-RateLimit-Reset: 1700000060
Retry-After: 12
```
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
After `retry_after_seconds` elapses, tokens refill and the client can make requests again.

### 4. Check & Clear Cache (`GET` / `DELETE /api/cache/{enrollment}`)
```bash
curl http://localhost:8000/api/cache/244510307001
curl -X DELETE http://localhost:8000/api/cache/244510307001
```

---

## Demo Data (`DEBUG=true`)

`data/students.json` contains sample Computer Engineering Semester 4 records:
- Valid sample enrollments: `244510307001`, `244510307002`, `244510307003`, `244510307109`
- Simulated upstream failure (for testing the Circuit Breaker): `999999999999`
  - Submitting `999999999999` five times consecutively trips the Circuit Breaker to `open`, causing `/api/health/` to return `503 degraded` until the 60-second cooldown expires.
