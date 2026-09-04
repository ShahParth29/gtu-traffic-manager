import time
import asyncio
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded

from app.core.rate_limiter import limiter
from app.core.cache import result_cache
from app.core.queue_manager import queue_manager
from app.routers import result, dashboard
from app.core.config import settings


# ── Startup / Shutdown ─────────────────────────────────────────────────────────

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Run background maintenance tasks while the server is up."""
    print(f"[STARTUP] {settings.APP_NAME} starting...")

    # Periodic cleanup task — runs every 5 minutes
    async def _cleanup_loop():
        while True:
            await asyncio.sleep(300)
            evicted = result_cache.evict_expired()
            cleaned = queue_manager.cleanup_old_requests()
            if evicted or cleaned:
                print(f"[MAINTENANCE] evicted {evicted} cache entries, cleaned {cleaned} old requests")

    cleanup_task = asyncio.create_task(_cleanup_loop())

    # Start queue background workers
    queue_manager.start_workers(settings.MAX_CONCURRENT_FETCHES)
    print(f"[STARTUP] Started {settings.MAX_CONCURRENT_FETCHES} queue workers")

    yield  # ← server is running

    # Stop queue background workers
    await queue_manager.stop_workers()
    print("[SHUTDOWN] Stopped queue workers")
    cleanup_task.cancel()
    print("[SHUTDOWN] Server shutting down.")


# ── App setup ──────────────────────────────────────────────────────────────────

app = FastAPI(
    title=settings.APP_NAME,
    description=(
        "Traffic management layer for GTU Results — "
        "rate limiting, caching, async queue, and circuit breaking."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

# SlowAPI rate limiter integration
app.state.limiter = limiter

@app.exception_handler(RateLimitExceeded)
async def custom_rate_limit_handler(request: Request, exc: RateLimitExceeded):
    from app.core.rate_limiter import token_bucket
    token_bucket.blocked_count += 1
    client_ip = request.client.host if request.client else "127.0.0.1"
    _ = token_bucket._buckets[client_ip]  # Initialize tracking for IP

    return JSONResponse(
        status_code=429,
        content={
            "detail": {
                "error": f"Rate limit exceeded: {exc.detail}",
                "retry_after_seconds": 60
            }
        }
    )

# CORS (allow frontend to call API)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Request logging middleware ─────────────────────────────────────────────────

@app.middleware("http")
async def log_requests(request: Request, call_next):
    start = time.time()
    response = await call_next(request)
    duration_ms = round((time.time() - start) * 1000, 1)
    print(
        f"{request.method} {request.url.path} "
        f"-> {response.status_code} ({duration_ms}ms) "
        f"[{request.client.host}]"
    )
    return response


# ── Routers ────────────────────────────────────────────────────────────────────

app.include_router(result.router)
app.include_router(dashboard.router)


# ── Static frontend ────────────────────────────────────────────────────────────

app.mount("/static", StaticFiles(directory="frontend"), name="static")


@app.get("/", include_in_schema=False)
async def serve_dashboard():
    return FileResponse("frontend/index.html")


@app.get("/api/")
async def root():
    return {
        "app": settings.APP_NAME,
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/api/health/",
        "stats": "/api/stats/",
    }
