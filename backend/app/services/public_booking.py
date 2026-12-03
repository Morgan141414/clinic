"""Persistence service for public booking requests."""

from __future__ import annotations

from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from ..models.domain import PatientConsent, PublicBookingRequest, PublicBookingStatus
from ..schemas import PublicBookingCreate


class PublicBookingService:
    """Persist a request and its consent atomically in PostgreSQL.

    This service deliberately never queries ``patients`` and never creates a
    ``Patient``. Public booking is a callback request; identity matching and
    clinical intake belong to a protected staff workflow.
    """

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create(self, payload: PublicBookingCreate, *, clinic_id: UUID, idempotency_key: str | None = None) -> UUID:
        request = PublicBookingRequest(
            clinic_id=clinic_id,
            service_code=payload.service,
            doctor_id=payload.doctor_id,
            starts_at=payload.starts_at,
            contact_name=payload.contact.name,
            contact_phone=payload.contact.phone,
            contact_email=payload.contact.email,
            status=PublicBookingStatus.RECEIVED,
            idempotency_key=idempotency_key,
        )
        self.session.add(request)
        await self.session.flush()
        self.session.add(
            PatientConsent(
                clinic_id=clinic_id,
                booking_request_id=request.id,
                consent_version=payload.consent_version,
                consent_text_hash=payload.consent_text_hash,
            )
        )
        await self.session.commit()
        return request.id
