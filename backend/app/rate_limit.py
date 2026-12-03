"""Rate-limit boundary used by unauthenticated public endpoints.

The API depends on the small ``RateLimiter`` protocol rather than a concrete
storage engine.  Development uses an in-memory implementation; production is
expected to use ``RedisRateLimiter`` so limits work across API replicas.
"""

from __future__ import annotations

import asyncio
import time
from collections import defaultdict, deque
from typing import Protocol


class RateLimiter(Protocol):
    """Minimal distributed-rate-limit contract."""

    async def allow(self, key: str, *, limit: int, window_seconds: int) -> bool:
        """Return whether the request may proceed in the current window."""


class InMemoryRateLimiter:
    """Development-only sliding-window limiter.

    It is intentionally process-local and must not be selected for staging or
    production, because separate workers would each have their own counters.
    """

    def __init__(self) -> None:
        self._events: dict[str, deque[float]] = defaultdict(deque)
        self._lock = asyncio.Lock()

    async def allow(self, key: str, *, limit: int, window_seconds: int) -> bool:
        now = time.monotonic()
        cutoff = now - window_seconds
        async with self._lock:
            events = self._events[key]
            while events and events[0] <= cutoff:
                events.popleft()
            if len(events) >= limit:
                return False
            events.append(now)
            return True


class RedisClient(Protocol):
    """Subset of an async Redis client needed by the adapter."""

    async def incr(self, key: str) -> int: ...

    async def expire(self, key: str, seconds: int) -> bool: ...


class RedisRateLimiter:
    """Redis-backed fixed-window adapter for multi-worker deployments.

    The first increment sets the TTL.  Redis handles the atomic increment;
    callers should use a sufficiently specific key (for example, a trusted
    client IP plus endpoint name).
    """

    def __init__(self, client: RedisClient, *, prefix: str = "clinic:rate-limit:") -> None:
        self.client = client
        self.prefix = prefix

    async def allow(self, key: str, *, limit: int, window_seconds: int) -> bool:
        bucket = int(time.time() // window_seconds)
        redis_key = f"{self.prefix}{key}:{bucket}"
        count = await self.client.incr(redis_key)
        if count == 1:
            await self.client.expire(redis_key, window_seconds + 1)
        return count <= limit


def build_rate_limiter(*, demo_mode: bool, redis_url: str | None, prefix: str) -> RateLimiter:
    """Build a limiter for any unauthenticated boundary.

    Demo mode may use a process-local limiter. Non-demo mode fails closed when
    Redis is unavailable; it never silently falls back to local state.
    """

    if demo_mode:
        return InMemoryRateLimiter()
    if not redis_url:
        raise RuntimeError("A Redis URL is required for rate limiting outside demo mode")
    try:
        from redis.asyncio import Redis
    except ImportError as exc:  # pragma: no cover - deployment configuration
        raise RuntimeError("The redis package is required outside demo mode") from exc
    return RedisRateLimiter(Redis.from_url(redis_url, decode_responses=True), prefix=prefix)


def build_public_booking_limiter(*, demo_mode: bool, redis_url: str | None) -> RateLimiter:
    """Build the configured boundary and fail closed without production Redis.

    Importing the Redis client lazily keeps demo/test startup independent from
    optional infrastructure while making a missing production dependency
    explicit instead of silently falling back to a local counter.
    """

    return build_rate_limiter(
        demo_mode=demo_mode,
        redis_url=redis_url,
        prefix="clinic:rate-limit:public-booking:",
    )
