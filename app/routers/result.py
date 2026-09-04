from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, field_validator
from app.core.cache import result_cache
from app.core.rate_limiter import limiter
from app.core.config import settings

router = APIRouter(prefix="/api", tags=["results"])


# ── Request / Response models ──────────────────────────────────────────────────

class ResultRequest(BaseModel):
    enrollment: str

    @field_validator("enrollment")
    @classmethod
    def validate_enrollment(cls, v: str) -> str:
        v = v.strip().upper()
        # GTU enrollment numbers are typically 12 digits
        if not v.isdigit() or not (10 <= len(v) <= 14):
            raise ValueError("Enrollment number must be 10–14 digits")
        return v


# ── Result lookup ─────────────────────────────────────────────────────────────

@router.post("/result/")
@limiter.limit(f"{settings.RATE_LIMIT_PER_MINUTE}/minute")
async def submit_result_request(request: Request, body: ResultRequest):
    """Check rate limit, check cache, and enqueue request on miss."""
    client_ip = request.client.host if request.client else "127.0.0.1"
    
    from app.core.rate_limiter import token_bucket
    from app.core.queue_manager import queue_manager
    
    # 1. Rate limiter (Token Bucket) check
    if not token_bucket.is_allowed(client_ip):
        raise HTTPException(
            status_code=429,
            detail={
                "error": "Rate limit exceeded (Token Bucket)",
                "retry_after_seconds": 15
            }
        )

    enrollment = body.enrollment

    # 2. Cache check
    cached_result = result_cache.get(enrollment)
    if cached_result:
        return JSONResponse({
            "status": "cached",
            "message": "Result fetched from cache.",
            "enrollment": enrollment,
            "result": cached_result,
        })

    # 3. Queue request
    try:
        queued_request = await queue_manager.enqueue(enrollment, client_ip)
        return JSONResponse({
            "status": "queued",
            "message": "Request queued successfully.",
            "request_id": queued_request.request_id,
            "queue_position": queue_manager.get_position(queued_request.request_id),
            "estimated_wait_seconds": (queue_manager.get_position(queued_request.request_id) or 1) * 2,
        })
    except OverflowError as e:
        raise HTTPException(status_code=503, detail=str(e))


@router.get("/result/status/{request_id}")
async def get_queue_status(request_id: str):
    """Poll queue status of an active request."""
    from app.core.queue_manager import queue_manager, RequestStatus
    
    req = queue_manager.get_request(request_id)
    if not req:
        raise HTTPException(status_code=404, detail="Request ID not found.")
        
    if req.status == RequestStatus.COMPLETED:
        return {
            "status": "completed",
            "result": req.result
        }
    elif req.status == RequestStatus.FAILED:
        return {
            "status": "failed",
            "error": req.error
        }
    else:
        return {
            "status": req.status,  # queued or processing
            "queue_position": queue_manager.get_position(request_id),
            "estimated_wait_seconds": (queue_manager.get_position(request_id) or 1) * 2,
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
