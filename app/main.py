import asyncio
import time
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.core.cache import result_cache
from app.core.config import settings
from app.core.queue_manager import queue_manager
from app.core.rate_limiter import get_client_ip, token_bucket
from app.routers import dashboard, result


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
            stale_buckets = token_bucket.cleanup_stale_buckets()
            if evicted or cleaned or stale_buckets:
                print(
                    f"[MAINTENANCE] evicted {evicted} cache entries, "
                    f"cleaned {cleaned} old requests, "
                    f"removed {stale_buckets} stale rate-limit buckets"
                )

    cleanup_task = asyncio.create_task(_cleanup_loop())

    # Start queue background workers
    queue_manager.start_workers(settings.MAX_CONCURRENT_FETCHES)
    print(f"[STARTUP] Started {settings.MAX_CONCURRENT_FETCHES} queue workers")

    yield  # ← server is running

    # Stop queue background workers
    await queue_manager.stop_workers()
    print("[SHUTDOWN] Stopped queue workers")
    cleanup_task.cancel()
    try:
        await cleanup_task
    except asyncio.CancelledError:
        pass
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

# CORS (allow configured origins to call API)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list(),
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Request logging middleware ─────────────────────────────────────────────────

@app.middleware("http")
async def log_requests(request: Request, call_next):
    start = time.time()
    response = await call_next(request)
    duration_ms = round((time.time() - start) * 1000, 1)
    client_host = get_client_ip(request) if request.client else "unknown"
    print(
        f"{request.method} {request.url.path} "
        f"-> {response.status_code} ({duration_ms}ms) "
        f"[{client_host}]"
    )
    return response


# ── Routers ────────────────────────────────────────────────────────────────────

app.include_router(result.router)
app.include_router(dashboard.router)


# ── Static frontend ────────────────────────────────────────────────────────────

FRONTEND_DIR = Path(__file__).resolve().parent.parent / "frontend"

app.mount("/static", StaticFiles(directory=str(FRONTEND_DIR)), name="static")


@app.get("/", include_in_schema=False)
async def serve_dashboard():
    return FileResponse(str(FRONTEND_DIR / "index.html"))


@app.get("/api/")
async def root():
    return {
        "app": settings.APP_NAME,
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/api/health/",
        "stats": "/api/stats/",
    }
