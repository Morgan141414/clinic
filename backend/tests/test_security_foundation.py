import asyncio

from fastapi.testclient import TestClient

from backend.app.main import app
from backend.app.rate_limit import InMemoryRateLimiter


def test_liveness_and_request_identity_headers() -> None:
    response = TestClient(app).get("/health/live")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
    assert response.headers["X-Request-ID"]
    assert response.headers["X-Correlation-ID"]


def test_request_id_is_safely_normalized() -> None:
    response = TestClient(app).get(
        "/health/live",
        headers={"X-Request-ID": "client-request-42", "X-Correlation-ID": "client-correlation-42"},
    )

    assert response.headers["X-Request-ID"] == "client-request-42"
    assert response.headers["X-Correlation-ID"] == "client-correlation-42"


def test_unauthenticated_error_keeps_legacy_detail_and_error_envelope() -> None:
    response = TestClient(app).get("/api/v1/auth/me")

    assert response.status_code == 401
    payload = response.json()
    assert payload["detail"] == "Authentication required"
    assert payload["error"]["code"] == "http_401"
    assert payload["error"]["request_id"]


def test_in_memory_limiter_enforces_window_limit() -> None:
    async def exercise() -> tuple[bool, bool, bool]:
        limiter = InMemoryRateLimiter()
        first = await limiter.allow("test", limit=2, window_seconds=60)
        second = await limiter.allow("test", limit=2, window_seconds=60)
        third = await limiter.allow("test", limit=2, window_seconds=60)
        return first, second, third

    assert asyncio.run(exercise()) == (True, True, False)
