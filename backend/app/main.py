from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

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
)

app.include_router(router, prefix="/api/v1")
app.include_router(auth_router, prefix="/api/v1")
app.include_router(public_booking_router, prefix="/api/v1")
app.include_router(smart_booking_router, prefix="/api/v1")


@app.get("/health", tags=["system"])
async def health() -> dict[str, str | bool]:
    return {"status": "ok", "demo_mode": settings.demo_mode, "service": "dental-atelier-api"}
