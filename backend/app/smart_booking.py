"""Smart Booking: patient intake separated from clinical diagnosis."""

from __future__ import annotations

from datetime import datetime, timezone
from uuid import UUID

from fastapi import APIRouter, Depends, Header, HTTPException, Request, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from .auth_api import require_domain_permission
from .core.config import get_settings
from .db.session import get_db_session
from .models.domain import Clinic, NotificationOutbox, SmartBookingRequest, SmartBookingStatus
from .schemas import SmartBookingCreate, SmartBookingResponse, SmartBookingStatusUpdate
from .security import AuthenticatedUser
from .services.smart_booking_workflow import transition_smart_booking

router = APIRouter(prefix="/booking", tags=["smart-booking"])

URGENT_FLAGS = {
    "breathing_difficulty",
    "swallowing_difficulty",
    "rapid_swelling",
    "uncontrolled_bleeding",
    "serious_trauma",
}


async def resolve_clinic_id(session: AsyncSession) -> UUID:
    configured = get_settings().public_booking_clinic_id
    if configured:
        try:
            configured_id = UUID(configured)
            if await session.scalar(select(Clinic.id).where(Clinic.id == configured_id)):
                return configured_id
        except ValueError:
            pass
    clinic_id = await session.scalar(select(Clinic.id).order_by(Clinic.created_at).limit(1))
    if clinic_id is None:
        raise HTTPException(status_code=503, detail="Clinic is not configured")
    return clinic_id


def priority_for(payload: SmartBookingCreate) -> str:
    if payload.scenario == "emergency" or any(payload.answers.get(key) is True for key in URGENT_FLAGS):
        return "urgent"
    if payload.scenario == "tooth_pain" and int(payload.answers.get("pain_intensity", 0) or 0) >= 7:
        return "high"
    return "normal"


def to_response(item: SmartBookingRequest) -> SmartBookingResponse:
    return SmartBookingResponse(
        id=item.id,
        scenario=item.scenario,
        service_code=item.service_code,
        contact_name=item.contact_name,
        contact_phone=item.contact_phone,
        contact_email=item.contact_email,
        preferred_at=item.preferred_at,
        status=item.status,
        priority=item.priority,
        answers=item.answers,
        selected_teeth=item.selected_teeth,
        medical_consent=item.medical_consent,
        marketing_consent=item.marketing_consent,
        created_at=item.created_at,
    )


@router.post("/requests", response_model=SmartBookingResponse, status_code=status.HTTP_201_CREATED)
async def create_smart_booking(
    payload: SmartBookingCreate,
    request: Request,
    idempotency_key: str | None = Header(default=None, alias="Idempotency-Key", max_length=128),
    session: AsyncSession = Depends(get_db_session),
) -> SmartBookingResponse:
    """Create a structured intake request; never creates a diagnosis or patient."""
    clinic_id = await resolve_clinic_id(session)
    if idempotency_key:
        existing = await session.scalar(
            select(SmartBookingRequest).where(
                SmartBookingRequest.clinic_id == clinic_id,
                SmartBookingRequest.idempotency_key == idempotency_key,
            )
        )
        if existing is not None:
            return to_response(existing)
    item = SmartBookingRequest(
        clinic_id=clinic_id,
        scenario=payload.scenario,
        service_code=payload.service_code,
        contact_name=payload.contact.name,
        contact_phone=payload.contact.phone,
        contact_email=payload.contact.email,
        preferred_at=payload.preferred_at,
        status=SmartBookingStatus.RECEIVED,
        priority=priority_for(payload),
        answers={**payload.answers, "source_ip": request.client.host if request.client else None},
        selected_teeth=payload.selected_teeth,
        consent_version=payload.consent_version,
        medical_consent=payload.medical_consent,
        marketing_consent=payload.marketing_consent,
        idempotency_key=idempotency_key,
    )
    session.add(item)
    await session.flush()
    session.add(NotificationOutbox(
        clinic_id=clinic_id,
        event_type="smart_booking.received",
        entity_type="smart_booking_request",
        entity_id=item.id,
        channel="internal",
        payload={"request_id": str(item.id), "priority": item.priority},
        status="pending",
        available_at=datetime.now(timezone.utc),
        dedupe_key=f"smart_booking:{item.id}:received",
    ))
    await session.commit()
    await session.refresh(item)
    return to_response(item)


@router.get("/requests", response_model=list[SmartBookingResponse])
async def list_smart_bookings(
    session: AsyncSession = Depends(get_db_session),
    scope: AuthenticatedUser | None = Depends(require_domain_permission("patients:read")),
) -> list[SmartBookingResponse]:
    clinic_id = scope.clinic_id if scope else await resolve_clinic_id(session)
    result = await session.scalars(
        select(SmartBookingRequest)
        .where(SmartBookingRequest.clinic_id == clinic_id)
        .order_by(SmartBookingRequest.created_at.desc())
    )
    return [to_response(item) for item in result.all()]


@router.get("/requests/{request_id}", response_model=SmartBookingResponse)
async def get_smart_booking(
    request_id: UUID,
    session: AsyncSession = Depends(get_db_session),
    scope: AuthenticatedUser | None = Depends(require_domain_permission("patients:read")),
) -> SmartBookingResponse:
    clinic_id = scope.clinic_id if scope else await resolve_clinic_id(session)
    item = await session.scalar(
        select(SmartBookingRequest).where(
            SmartBookingRequest.id == request_id,
            SmartBookingRequest.clinic_id == clinic_id,
        )
    )
    if item is None:
        raise HTTPException(status_code=404, detail="Booking request not found")
    return to_response(item)


@router.patch("/requests/{request_id}/status", response_model=SmartBookingResponse)
async def update_smart_booking_status(
    request_id: UUID,
    payload: SmartBookingStatusUpdate,
    session: AsyncSession = Depends(get_db_session),
    scope: AuthenticatedUser | None = Depends(require_domain_permission("appointments:write")),
) -> SmartBookingResponse:
    clinic_id = scope.clinic_id if scope else await resolve_clinic_id(session)
    item = await transition_smart_booking(
        session,
        request_id=request_id,
        clinic_id=clinic_id,
        target=SmartBookingStatus(payload.status),
        actor_user_id=scope.id if scope else None,
        reason=payload.reason,
    )
    return to_response(item)
