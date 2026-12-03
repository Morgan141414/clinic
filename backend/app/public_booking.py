"""Unauthenticated public booking boundary.

This router accepts only scheduling and callback data. It does not accept a
patient id, IIN, diagnosis, medical history, or any other clinical field.
"""

from __future__ import annotations

from functools import lru_cache
from uuid import UUID, uuid4

from fastapi import APIRouter, Depends, Header, HTTPException, Request, status
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession

from .core.config import get_settings
from .db.session import get_db_session
from .models.domain import Doctor, PublicBookingRequest
from .rate_limit import InMemoryRateLimiter, RateLimiter, build_public_booking_limiter
from .schemas import PublicBookingAcknowledgement, PublicBookingCreate
from .services.public_booking import PublicBookingService

router = APIRouter(prefix="/public", tags=["public-booking"])
_demo_limiter = InMemoryRateLimiter()


@lru_cache(maxsize=4)
def _configured_limiter(demo_mode: bool, redis_url: str | None) -> RateLimiter:
    return build_public_booking_limiter(demo_mode=demo_mode, redis_url=redis_url)


async def get_public_booking_limiter() -> RateLimiter:
    """Return the environment-approved limiter; never fall back in production."""

    settings = get_settings()
    if settings.demo_mode:
        return _demo_limiter
    try:
        return _configured_limiter(settings.demo_mode, settings.redis_url)
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail="Public booking is temporarily unavailable") from exc


def _client_key(request: Request) -> str:
    """Use the direct peer address; forwarded headers require trusted proxy config."""

    return request.client.host if request.client else "unknown"


@router.post(
    "/booking",
    response_model=PublicBookingAcknowledgement,
    status_code=status.HTTP_202_ACCEPTED,
    summary="Submit a public appointment request",
)
async def create_public_booking(
    payload: PublicBookingCreate,
    request: Request,
    idempotency_key: str | None = Header(default=None, alias="Idempotency-Key", max_length=128),
    session: AsyncSession = Depends(get_db_session),
    limiter: RateLimiter = Depends(get_public_booking_limiter),
) -> PublicBookingAcknowledgement:
    """Accept a non-enumerating callback request.

    In demo mode, only a synthetic acknowledgement is returned and nothing is
    persisted. In PostgreSQL mode, the request and immutable consent receipt
    are committed together. The response never says whether a patient,
    doctor, or appointment already exists.
    """

    settings = get_settings()
    allowed = await limiter.allow(
        f"public-booking:{_client_key(request)}",
        limit=settings.public_booking_rate_limit,
        window_seconds=settings.public_booking_rate_window_seconds,
    )
    if not allowed:
        raise HTTPException(status_code=429, detail="Too many booking requests", headers={"Retry-After": str(settings.public_booking_rate_window_seconds)})

    if settings.demo_mode:
        return PublicBookingAcknowledgement(reference=uuid4())

    if not settings.public_booking_clinic_id:
        raise HTTPException(status_code=503, detail="Public booking is temporarily unavailable")
    try:
        clinic_id = UUID(settings.public_booking_clinic_id)
    except ValueError as exc:
        raise HTTPException(status_code=503, detail="Public booking is temporarily unavailable") from exc

    # A missing doctor is reported only as a generic request failure. No
    # patient lookup is performed, so this cannot disclose patient existence.
    doctor = await session.scalar(
        select(Doctor.id).where(Doctor.id == payload.doctor_id, Doctor.clinic_id == clinic_id)
    )
    if doctor is None:
        raise HTTPException(status_code=400, detail="The requested booking option is unavailable")
    if idempotency_key:
        existing_id = await session.scalar(
            select(PublicBookingRequest.id).where(
                PublicBookingRequest.clinic_id == clinic_id,
                PublicBookingRequest.idempotency_key == idempotency_key,
            )
        )
        if existing_id is not None:
            return PublicBookingAcknowledgement(reference=existing_id)
    try:
        reference = await PublicBookingService(session).create(payload, clinic_id=clinic_id, idempotency_key=idempotency_key)
    except SQLAlchemyError as exc:
        await session.rollback()
        raise HTTPException(status_code=503, detail="Public booking is temporarily unavailable") from exc
    return PublicBookingAcknowledgement(reference=reference)
