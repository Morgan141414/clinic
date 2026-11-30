from datetime import datetime, timedelta
from uuid import UUID

from sqlalchemy import and_, select
from sqlalchemy.ext.asyncio import AsyncSession

from ..models.domain import Appointment, AppointmentStatus, Doctor, Patient
from ..schemas import AppointmentCreate


class AppointmentConflictError(Exception):
    """Raised when a doctor has an overlapping active appointment."""


class AppointmentService:
    """Transactional appointment rules for the PostgreSQL-backed application."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def ensure_no_doctor_conflict(self, payload: AppointmentCreate, clinic_id: UUID) -> None:
        # Lock the doctor row so concurrent booking requests serialize on the same resource.
        doctor_result = await self.session.execute(
            select(Doctor.id).where(
                Doctor.id == payload.doctor_id,
                Doctor.clinic_id == clinic_id,
            ).with_for_update()
        )
        if doctor_result.scalar_one_or_none() is None:
            raise LookupError("Doctor not found")

        patient_result = await self.session.execute(
            select(Patient.id).where(
                Patient.id == payload.patient_id,
                Patient.clinic_id == clinic_id,
            )
        )
        if patient_result.scalar_one_or_none() is None:
            raise LookupError("Patient not found")
        requested_end = payload.starts_at + timedelta(minutes=payload.duration_minutes)
        result = await self.session.execute(
            select(Appointment).where(
                and_(
                    Appointment.clinic_id == clinic_id,
                    Appointment.doctor_id == payload.doctor_id,
                    Appointment.status.in_([AppointmentStatus.NEW, AppointmentStatus.CONFIRMED, AppointmentStatus.COMPLETED]),
                    Appointment.starts_at < requested_end,
                )
            )
        )
        for existing in result.scalars():
            existing_end = existing.starts_at + timedelta(minutes=existing.duration_minutes)
            if existing_end > payload.starts_at:
                raise AppointmentConflictError("Doctor already has an appointment at this time")

    async def create(self, payload: AppointmentCreate, *, clinic_id: UUID, patient_id: UUID, doctor_id: UUID) -> Appointment:
        if patient_id != payload.patient_id or doctor_id != payload.doctor_id:
            raise ValueError("Appointment resource identifiers do not match payload")
        async def persist() -> Appointment:
            await self.ensure_no_doctor_conflict(payload, clinic_id)
            appointment = Appointment(
                clinic_id=clinic_id,
                patient_id=patient_id,
                doctor_id=doctor_id,
                starts_at=payload.starts_at,
                duration_minutes=payload.duration_minutes,
                status=AppointmentStatus.NEW,
            )
            self.session.add(appointment)
            await self.session.flush()
            return appointment

        try:
            if self.session.in_transaction():
                appointment = await persist()
                await self.session.commit()
                return appointment
            async with self.session.begin():
                return await persist()
        except Exception:
            await self.session.rollback()
            raise
