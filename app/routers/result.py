from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, field_validator

from app.core.cache import result_cache
from app.core.queue_manager import RequestStatus, queue_manager
from app.core.rate_limiter import get_client_ip, token_bucket

router = APIRouter(prefix="/api", tags=["results"])


# ── Helpers ───────────────────────────────────────────────────────────────────

def _validate_enrollment_value(raw: str) -> str:
    value = raw.strip().upper()
    # GTU enrollment numbers are typically 12 digits (accept 10–14 digits)
    if not value.isdigit() or not (10 <= len(value) <= 14):
        raise ValueError("Enrollment number must be 10–14 digits")
    return value


# ── Request / Response models ─────────────────────────────────────────────────

class ResultRequest(BaseModel):
    enrollment: str

    @field_validator("enrollment")
    @classmethod
    def validate_enrollment(cls, v: str) -> str:
        return _validate_enrollment_value(v)


# ── Result lookup ─────────────────────────────────────────────────────────────

@router.post("/result/")
async def submit_result_request(request: Request, body: ResultRequest):
    """Check rate limit, check cache, and enqueue request on miss."""
    client_ip = get_client_ip(request)

    # 1. Unified Token Bucket rate limit check
    decision = token_bucket.check(client_ip)
    if not decision.allowed:
        return JSONResponse(
            status_code=429,
            headers=decision.headers(),
            content={
                "detail": {
                    "error": "Rate limit exceeded. Too many requests.",
                    "limit": decision.limit,
                    "window_seconds": decision.window_seconds,
                    "retry_after_seconds": decision.retry_after_seconds,
                }
            },
        )

    enrollment = body.enrollment

    # 2. Cache check
    cached_result = result_cache.get(enrollment)
    if cached_result:
        return JSONResponse(
            status_code=200,
            headers=decision.headers(),
            content={
                "status": "cached",
                "message": "Result fetched from cache.",
                "enrollment": enrollment,
                "result": cached_result,
            },
        )

    # 3. Queue request
    try:
        queued_request = await queue_manager.enqueue(enrollment, client_ip)
        position = queue_manager.get_position(queued_request.request_id)
        return JSONResponse(
            status_code=200,
            headers=decision.headers(),
            content={
                "status": "queued",
                "message": "Request queued successfully.",
                "request_id": queued_request.request_id,
                "queue_position": position,
                "estimated_wait_seconds": (position or 1) * 2,
            },
        )
    except OverflowError as e:
        raise HTTPException(status_code=503, detail=str(e))


@router.get("/result/status/{request_id}")
async def get_queue_status(request_id: str):
    """Poll queue status of an active request."""
    req = queue_manager.get_request(request_id.strip().upper())
    if not req:
        raise HTTPException(status_code=404, detail="Request ID not found.")

    if req.status == RequestStatus.COMPLETED:
        return {
            "status": "completed",
            "result": req.result,
        }
    if req.status == RequestStatus.FAILED:
        return {
            "status": "failed",
            "error": req.error,
        }

    position = queue_manager.get_position(req.request_id)
    return {
        "status": req.status,  # queued or processing
        "queue_position": position,
        "estimated_wait_seconds": (position or 1) * 2,
    }


# ── Cache management ──────────────────────────────────────────────────────────

@router.get("/cache/{enrollment}")
async def check_cache(enrollment: str):
    """Check whether a result for `enrollment` is currently cached."""
    try:
        normalized = _validate_enrollment_value(enrollment)
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))

    cached_result = result_cache.get(normalized, count_stats=False)
    if cached_result is None:
        return {
            "enrollment": normalized,
            "cached": False,
        }
    return {
        "enrollment": normalized,
        "cached": True,
        "result": cached_result,
    }


@router.delete("/cache/{enrollment}")
async def clear_cache_entry(enrollment: str):
    """Delete a cached result entry for `enrollment`."""
    try:
        normalized = _validate_enrollment_value(enrollment)
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))

    removed = result_cache.delete(normalized)
    if not removed:
        raise HTTPException(
            status_code=404,
            detail=f"No cached entry found for enrollment {normalized}.",
        )
    return {
        "enrollment": normalized,
        "deleted": True,
        "message": "Cache entry cleared.",
    }


def _normalize_grade(value: int | float) -> str:
    if value >= 90:
        return "O"
    if value >= 80:
        return "A+"
    if value >= 70:
        return "A"
    if value >= 60:
        return "B+"
    if value >= 50:
        return "B"
    if value >= 40:
        return "C"
    return "F"
