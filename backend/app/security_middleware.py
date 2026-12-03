"""Request identity and fail-closed public boundary middleware."""

from __future__ import annotations

import re
from collections.abc import Awaitable, Callable
from uuid import uuid4

from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response

from .core.config import get_settings
from .rate_limit import RateLimiter, build_rate_limiter

_REQUEST_ID = re.compile(r"^[A-Za-z0-9._:-]{1,128}$")
_LOGIN_PATH = "/api/v1/auth/login"
_SMART_BOOKING_PATH = "/api/v1/booking/requests"
_LOGIN_LIMIT = 5
_LOGIN_WINDOW_SECONDS = 60


def _safe_id(value: str | None) -> str:
    return value if value and _REQUEST_ID.fullmatch(value) else str(uuid4())


def _client_key(request: Request) -> str:
    # Do not trust X-Forwarded-For here. Proxy trust must be configured before
    # using forwarded client identity for abuse controls.
    return request.client.host if request.client else "unknown"


class SecurityMiddleware(BaseHTTPMiddleware):
    """Attach correlation headers and rate-limit public authentication edges."""

    def __init__(self, app: Callable, *, login_limiter: RateLimiter, smart_booking_limiter: RateLimiter) -> None:
        super().__init__(app)
        self.login_limiter = login_limiter
        self.smart_booking_limiter = smart_booking_limiter

    async def dispatch(self, request: Request, call_next: Callable[[Request], Awaitable[Response]]) -> Response:
        request_id = _safe_id(request.headers.get("X-Request-ID"))
        correlation_id = _safe_id(request.headers.get("X-Correlation-ID"))
        request.state.request_id = request_id
        request.state.correlation_id = correlation_id

        limiter: RateLimiter | None = None
        limit = 0
        window = 0
        boundary = ""
        if request.method == "POST" and request.url.path == _LOGIN_PATH:
            limiter, limit, window, boundary = self.login_limiter, _LOGIN_LIMIT, _LOGIN_WINDOW_SECONDS, "login"
        elif request.method == "POST" and request.url.path == _SMART_BOOKING_PATH:
            settings = get_settings()
            limiter, limit, window, boundary = (
                self.smart_booking_limiter,
                settings.public_booking_rate_limit,
                settings.public_booking_rate_window_seconds,
                "smart-booking",
            )

        if limiter is not None:
            try:
                allowed = await limiter.allow(
                    f"{boundary}:{_client_key(request)}",
                    limit=limit,
                    window_seconds=window,
                )
            except Exception:
                # A non-demo limiter must fail closed; do not reveal Redis or
                # network details to an unauthenticated caller.
                if not get_settings().demo_mode:
                    response = self._json_error(request, 503, "security_boundary_unavailable", "Service temporarily unavailable")
                    self._set_identity_headers(response, request_id, correlation_id)
                    return response
                raise
            if not allowed:
                response = self._json_error(request, 429, "rate_limited", "Too many requests")
                response.headers["Retry-After"] = str(window)
                self._set_identity_headers(response, request_id, correlation_id)
                return response

        response = await call_next(request)
        response.headers["X-Request-ID"] = request_id
        response.headers["X-Correlation-ID"] = correlation_id
        return response

    @staticmethod
    def _set_identity_headers(response: Response, request_id: str, correlation_id: str) -> None:
        response.headers["X-Request-ID"] = request_id
        response.headers["X-Correlation-ID"] = correlation_id

    @staticmethod
    def _json_error(request: Request, status_code: int, code: str, message: str) -> JSONResponse:
        return JSONResponse(
            status_code=status_code,
            content={
                "detail": message,
                "error": {"code": code, "message": message, "request_id": getattr(request.state, "request_id", None)},
            },
        )


def build_security_limiters() -> tuple[RateLimiter, RateLimiter]:
    settings = get_settings()
    return (
        build_rate_limiter(demo_mode=settings.demo_mode, redis_url=settings.redis_url, prefix="clinic:rate-limit:login:"),
        build_rate_limiter(demo_mode=settings.demo_mode, redis_url=settings.redis_url, prefix="clinic:rate-limit:smart-booking:"),
    )
