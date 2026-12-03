from fastapi import FastAPI, HTTPException, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError
from fastapi.encoders import jsonable_encoder
from fastapi.responses import JSONResponse
from sqlalchemy import text

from .db.session import engine
from .security_middleware import SecurityMiddleware, build_security_limiters

from .api import router
from .auth_api import router as auth_router
from .core.config import settings
from .public_booking import router as public_booking_router
from .smart_booking import router as smart_booking_router


app = FastAPI(
    title="Dental Atelier API",
    version="0.1.0",
    description="Safe in-memory MVP API using fictional demonstration data only.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=False,
    allow_methods=["GET", "POST", "PATCH", "PUT", "OPTIONS"],
    allow_headers=["Content-Type", "Authorization"],
    expose_headers=["X-Request-ID", "X-Correlation-ID"],
)

_login_limiter, _smart_booking_limiter = build_security_limiters()
app.add_middleware(
    SecurityMiddleware,
    login_limiter=_login_limiter,
    smart_booking_limiter=_smart_booking_limiter,
)

app.include_router(router, prefix="/api/v1")
app.include_router(auth_router, prefix="/api/v1")
app.include_router(public_booking_router, prefix="/api/v1")
app.include_router(smart_booking_router, prefix="/api/v1")


@app.get("/health", tags=["system"])
async def health() -> dict[str, str | bool]:
    return {"status": "ok", "demo_mode": settings.demo_mode, "service": "dental-atelier-api"}


@app.get("/health/live", tags=["system"])
async def liveness() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/health/ready", tags=["system"])
async def readiness() -> JSONResponse:
    if settings.demo_mode:
        return JSONResponse(status_code=200, content={"status": "ready"})
    try:
        async with engine.connect() as connection:
            await connection.execute(text("SELECT 1"))
        if settings.redis_url:
            from redis.asyncio import Redis

            redis = Redis.from_url(settings.redis_url, decode_responses=True)
            try:
                await redis.ping()
            finally:
                await redis.aclose()
    except Exception:
        return JSONResponse(status_code=503, content={"status": "unavailable"})
    return JSONResponse(status_code=200, content={"status": "ready"})


def _request_id(request: Request) -> str | None:
    return getattr(request.state, "request_id", None)


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException) -> JSONResponse:
    message = exc.detail if isinstance(exc.detail, str) else "Request failed"
    response = JSONResponse(
        status_code=exc.status_code,
        content={
            "detail": jsonable_encoder(exc.detail),
            "error": {"code": f"http_{exc.status_code}", "message": message, "request_id": _request_id(request)},
        },
        headers=exc.headers,
    )
    return response


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "detail": jsonable_encoder(exc.errors()),
            "error": {"code": "validation_error", "message": "Request validation failed", "request_id": _request_id(request)},
        },
    )


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    return JSONResponse(
        status_code=500,
        content={
            "detail": "Internal server error",
            "error": {"code": "internal_error", "message": "Internal server error", "request_id": _request_id(request)},
        },
    )
