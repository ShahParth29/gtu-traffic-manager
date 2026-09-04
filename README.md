# GTU Traffic Manager 🚦

A traffic management layer for GTU Result day — rate limiting, in-memory caching,
async request queue, and circuit breaking so thousands of students can get results
without crashing the portal.

## Quick Start

```bash
# 1. Create virtual environment
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the server
uvicorn app.main:app --reload --port 8000
```

Then open http://localhost:8000 for the live dashboard.

API docs: http://localhost:8000/docs

---

## Architecture

```
Student Browser
     │
     ▼
┌─────────────────────────────────────────────────────┐
│                    FastAPI App                       │
│                                                      │
│  ┌──────────────┐   ┌────────────┐   ┌───────────┐  │
│  │  SlowAPI     │   │   Token    │   │  Request  │  │
│  │  Rate Limit  │──▶│   Bucket   │──▶│  Logger   │  │
│  │  5 req/min   │   │  (burst)   │   │Middleware │  │
│  └──────────────┘   └────────────┘   └───────────┘  │
│                                            │         │
│                              ┌─────────────▼──────┐  │
│                              │   TTL Cache (10m)  │  │
│                              │   HIT → return now │  │
│                              └──────────┬─────────┘  │
│                                         │ MISS       │
│                              ┌──────────▼─────────┐  │
│                              │  asyncio Queue     │  │
│                              │  (max 500 items)   │  │
│                              └──────────┬─────────┘  │
│                                         │            │
│                              ┌──────────▼─────────┐  │
│                              │ Background Worker  │  │
│                              │ (3 concurrent max) │  │
│                              └──────────┬─────────┘  │
│                                         │            │
│                              ┌──────────▼─────────┐  │
│                              │  Circuit Breaker   │  │
│                              │  GTU Fetcher       │  │
│                              └────────────────────┘  │
└─────────────────────────────────────────────────────┘
```

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/result/` | Submit enrollment number |
| GET | `/api/result/status/{id}` | Poll queue status |
| GET | `/api/stats/` | Live system stats |
| GET | `/api/health/` | System health check |
| GET | `/api/cache/{enrollment}` | Check cache |
| DELETE | `/api/cache/{enrollment}` | Clear cache entry |

---

## How to Connect to Real GTU

In `app/services/gtu_fetcher.py`:

1. Open https://www.gtu.ac.in/result.aspx in Chrome DevTools → Network
2. Submit your enrollment → copy the POST request payload
3. Update `_build_payload()` with the real form field names
4. Update `_parse_result()` to match the actual HTML table GTU returns
5. Set `DEBUG=false` in `.env` to disable mock results

---

## Configuration (.env)

| Variable | Default | Meaning |
|----------|---------|---------|
| `RATE_LIMIT_PER_MINUTE` | 5 | Max requests per IP per minute |
| `CACHE_TTL_SECONDS` | 600 | How long to cache results (10 min) |
| `MAX_QUEUE_SIZE` | 1000 | Max queued requests before rejecting |
| `MAX_CONCURRENT_FETCHES` | 50 | Parallel GTU requests at once (Queue worker threads) |
| `DEBUG` | true | Use mock results if GTU unreachable |
| `CIRCUIT_BREAKER_THRESHOLD` | 5 | Consecutive failures before circuit opens |
| `CIRCUIT_BREAKER_COOLDOWN` | 60 | Cooldown time in seconds before trying downstream server again |

---

## Local Development & Testing Guide

When `DEBUG=true` in `.env`, you can test all the traffic management layers deterministically:

1. **Database Lookup**:
   - Querying a valid enrollment number from `data/students.json` (e.g., `244510307109`) will return that student's actual scorecard, subject grades, and SPI metrics.

2. **Rate Limiter (Token Bucket & SlowAPI)**:
   - Make more than 5 requests in a minute. The 6th request will be blocked with `429 Too Many Requests`.
   - The blocked counts and block rate will update dynamically in the **Rate Limiter** card.

3. **Circuit Breaker**:
   - Querying the fictional enrollment number `999999999999` will simulate a downstream GTU server failure (HTTP 500).
   - This increments `Consecutive failures` by 1.
   - Doing this 5 times in a row will trip the Circuit Breaker to the **`OPEN`** state.
   - While `OPEN`, all subsequent queries will fail immediately. It will automatically move to **`HALF-OPEN`** after 60 seconds of cooldown.

---

## Core Concepts (for Interview)

| Concept | File | What It Does |
|---------|------|--------------|
| Rate Limiting | `core/rate_limiter.py` | SlowAPI: max 5 req/min per IP |
| Token Bucket | `core/rate_limiter.py` | Burst control with refilling tokens |
| TTL Cache | `core/cache.py` | Stores results for 10 min to avoid repeat fetches |
| Async Queue | `core/queue_manager.py` | Lines up requests; shows live position |
| Circuit Breaker | `services/gtu_fetcher.py` | Stops calling GTU if it's down (threshold: 5 failures) |
| Middleware | `app/main.py` | Logs every request with timing |
| Background Tasks | `routers/result.py` | Processes queue without blocking the API (via 50 workers) |

