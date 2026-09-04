from fastapi import APIRouter
from app.core.cache import result_cache
from app.core.queue_manager import queue_manager
from app.core.rate_limiter import token_bucket
from app.services.gtu_fetcher import circuit_breaker

router = APIRouter(prefix="/api", tags=["dashboard"])


@router.get("/stats/")
async def get_stats():
    """
    Live dashboard stats — all subsystems in one response.
    Refresh every 2s on the frontend to get a live view.
    """
    return {
        "queue": queue_manager.stats(),
        "cache": result_cache.stats(),
        "rate_limiter": token_bucket.stats(),
        "circuit_breaker": circuit_breaker.stats(),
    }


@router.get("/health/")
async def health_check():
    """
    Quick system health check.
    Returns 200 OK if system can accept requests, 503 if overloaded.
    """
    queue_size = queue_manager.queue_size()
    cb_open = circuit_breaker.is_open()

    from app.core.config import settings
    queue_pct = queue_size / settings.MAX_QUEUE_SIZE

    if cb_open:
        status = "degraded"
        message = "GTU server is unreachable. Requests will fail."
    elif queue_pct > 0.9:
        status = "overloaded"
        message = f"Queue is {round(queue_pct * 100)}% full. Requests may be rejected."
    elif queue_pct > 0.5:
        status = "busy"
        message = f"High traffic. Queue at {round(queue_pct * 100)}% capacity."
    else:
        status = "healthy"
        message = "System is operating normally."

    from fastapi.responses import JSONResponse
    return JSONResponse(
        content={
            "status": status,
            "message": message,
            "queue_size": queue_size,
            "circuit_breaker": circuit_breaker.state,
        },
        status_code=200 if status == "healthy" else 503,
    )
