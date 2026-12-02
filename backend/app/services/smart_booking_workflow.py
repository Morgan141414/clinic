"""Transactional workflow for Smart Booking requests."""

from __future__ import annotations

from datetime import datetime, timezone
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..models.domain import NotificationOutbox, SmartBookingRequest, SmartBookingStatus, SmartBookingStatusHistory

ALLOWED_TRANSITIONS: dict[SmartBookingStatus, set[SmartBookingStatus]] = {
    SmartBookingStatus.RECEIVED: {SmartBookingStatus.IN_REVIEW, SmartBookingStatus.DECLINED},
    SmartBookingStatus.IN_REVIEW: {SmartBookingStatus.CONFIRMED, SmartBookingStatus.DECLINED},
    SmartBookingStatus.CONFIRMED: {SmartBookingStatus.DECLINED},
    SmartBookingStatus.DECLINED: set(),
}


async def transition_smart_booking(
    session: AsyncSession,
    *,
    request_id: UUID,
    clinic_id: UUID,
    target: SmartBookingStatus,
    actor_user_id: UUID | None,
    reason: str | None,
) -> SmartBookingRequest:
    item = await session.scalar(
        select(SmartBookingRequest)
        .where(SmartBookingRequest.id == request_id, SmartBookingRequest.clinic_id == clinic_id)
        .with_for_update()
    )
    if item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Booking request not found")

    current = SmartBookingStatus(item.status)
    if target == current:
        return item
    if target not in ALLOWED_TRANSITIONS[current]:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Invalid booking status transition: {current} -> {target}",
        )
    if target == SmartBookingStatus.DECLINED and not (reason and reason.strip()):
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="A reason is required when declining a request")

    now = datetime.now(timezone.utc)
    item.status = target
    session.add(SmartBookingStatusHistory(
        clinic_id=clinic_id,
        booking_request_id=item.id,
        from_status=current,
        to_status=target,
        reason=reason.strip() if reason else None,
        actor_user_id=actor_user_id,
        created_at=now,
    ))
    session.add(NotificationOutbox(
        clinic_id=clinic_id,
        event_type=f"smart_booking.{target.value}",
        entity_type="smart_booking_request",
        entity_id=item.id,
        channel="internal",
        payload={"request_id": str(item.id), "from_status": current.value, "to_status": target.value},
        status="pending",
        available_at=now,
        dedupe_key=f"smart_booking:{item.id}:status:{target.value}",
    ))
    await session.commit()
    await session.refresh(item)
    return item
