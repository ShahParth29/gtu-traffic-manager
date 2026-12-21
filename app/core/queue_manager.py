import asyncio
import uuid
import time
from enum import Enum
from typing import Optional
from app.core.config import settings


class RequestStatus(str, Enum):
    QUEUED = "queued"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    CACHED = "cached"


class QueuedRequest:
    """Represents a single student result request in the queue."""

    def __init__(self, enrollment: str, ip: str):
        self.request_id: str = str(uuid.uuid4())[:8].upper()   # Short, readable ID
        self.enrollment: str = enrollment
        self.ip: str = ip
        self.status: RequestStatus = RequestStatus.QUEUED
        self.result: Optional[dict] = None
        self.error: Optional[str] = None
        self.created_at: float = time.time()
        self.started_at: Optional[float] = None
        self.completed_at: Optional[float] = None
        self.future: asyncio.Future = asyncio.get_running_loop().create_future()

    def mark_processing(self):
        self.status = RequestStatus.PROCESSING
        self.started_at = time.time()

    def mark_completed(self, result: dict):
        self.status = RequestStatus.COMPLETED
        self.result = result
        self.completed_at = time.time()
        if not self.future.done():
            self.future.set_result(result)

    def mark_failed(self, error: str):
        self.status = RequestStatus.FAILED
        self.error = error
        self.completed_at = time.time()
        if not self.future.done():
            self.future.set_exception(Exception(error))

    def wait_time_seconds(self) -> float:
        end = self.completed_at or time.time()
        return round(end - self.created_at, 2)

    def to_dict(self) -> dict:
        return {
            "request_id": self.request_id,
            "enrollment": self.enrollment,
            "status": self.status,
            "result": self.result,
            "error": self.error,
            "wait_time_seconds": self.wait_time_seconds(),
            "created_at": self.created_at,
        }


class QueueManager:
    """
    Async queue that limits concurrent GTU fetches to avoid overwhelming the target server.
    Students are served in FIFO order with live position tracking.
    """

    def __init__(self):
        self._loop: Optional[asyncio.AbstractEventLoop] = None
        self._queue: asyncio.Queue = asyncio.Queue(maxsize=settings.MAX_QUEUE_SIZE)
        self._requests: dict[str, QueuedRequest] = {}   # request_id → QueuedRequest
        self._semaphore = asyncio.Semaphore(settings.MAX_CONCURRENT_FETCHES)
        self.total_processed: int = 0
        self.total_failed: int = 0
        self._workers: list[asyncio.Task] = []

    async def enqueue(self, enrollment: str, ip: str) -> QueuedRequest:
        """Add a request to the queue. Raises if queue is full."""
        if self._queue.full():
            raise OverflowError(
                f"Queue is full ({settings.MAX_QUEUE_SIZE} requests). Please try again later."
            )
        req = QueuedRequest(enrollment, ip)
        self._requests[req.request_id] = req
        await self._queue.put(req)
        return req

    async def dequeue(self) -> QueuedRequest:
        """Worker calls this to pick the next request."""
        req = await self._queue.get()
        req.mark_processing()
        return req

    def task_done(self):
        """Must be called after dequeue is finished processing."""
        self._queue.task_done()

    def get_request(self, request_id: str) -> Optional[QueuedRequest]:
        return self._requests.get(request_id)

    def get_position(self, request_id: str) -> Optional[int]:
        """
        Returns 1-based queue position for a QUEUED request.
        Returns 0 if the request is currently PROCESSING.
        Returns None if not found or already done.
        """
        req = self._requests.get(request_id)
        if not req or req.status in (RequestStatus.COMPLETED, RequestStatus.FAILED, RequestStatus.CACHED):
            return None
        if req.status == RequestStatus.PROCESSING:
            return 0
        # Count position in queue snapshot
        items = list(self._queue._queue)
        for i, item in enumerate(items):
            if item.request_id == request_id:
                return i + 1
        return None

    def queue_size(self) -> int:
        return self._queue.qsize()

    def stats(self) -> dict:
        active = sum(1 for r in self._requests.values() if r.status == RequestStatus.PROCESSING)
        return {
            "queue_size": self.queue_size(),
            "active_processing": active,
            "total_processed": self.total_processed,
            "total_failed": self.total_failed,
            "max_queue_size": settings.MAX_QUEUE_SIZE,
            "max_concurrent": settings.MAX_CONCURRENT_FETCHES,
        }

    def cleanup_old_requests(self, max_age_seconds: int = 3600):
        """Remove completed requests older than max_age_seconds to free memory."""
        now = time.time()
        to_delete = [
            rid for rid, req in self._requests.items()
            if req.status in (RequestStatus.COMPLETED, RequestStatus.FAILED)
            and req.completed_at
            and (now - req.completed_at) > max_age_seconds
        ]
        for rid in to_delete:
            del self._requests[rid]
        return len(to_delete)

    def start_workers(self, num_workers: int):
        """Start background worker tasks."""
        running_loop = asyncio.get_running_loop()
        if self._loop is not running_loop:
            self._queue = asyncio.Queue(maxsize=settings.MAX_QUEUE_SIZE)
            self._semaphore = asyncio.Semaphore(settings.MAX_CONCURRENT_FETCHES)
            self._loop = running_loop
        self._workers = [
            asyncio.create_task(self._worker_loop())
            for _ in range(num_workers)
        ]

    async def stop_workers(self):
        """Cancel and clean up all worker tasks."""
        for worker in self._workers:
            worker.cancel()
        if self._workers:
            await asyncio.gather(*self._workers, return_exceptions=True)
            self._workers = []

    async def _worker_loop(self):
        """Worker loop to process requests in background."""
        from app.services.gtu_fetcher import fetch_result
        from app.core.cache import result_cache

        while True:
            try:
                req = await self.dequeue()
            except asyncio.CancelledError:
                break
            except Exception:
                continue

            try:
                # Check cache in case it got cached while in the queue (without double-counting misses)
                cached = result_cache.get(req.enrollment, count_stats=False)
                if cached:
                    req.mark_completed(cached)
                else:
                    async with self._semaphore:
                        # fetch_result implements mock fallback and circuit breaker failures
                        result = await fetch_result(req.enrollment)
                        result_cache.set(req.enrollment, result)
                        req.mark_completed(result)
                self.total_processed += 1
            except Exception as e:
                req.mark_failed(str(e))
                self.total_failed += 1
            finally:
                self.task_done()


# Singleton shared across the app
queue_manager = QueueManager()
