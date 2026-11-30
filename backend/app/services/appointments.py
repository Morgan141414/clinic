from datetime import datetime, timedelta
from uuid import UUID

from ..schemas import Appointment


ACTIVE_STATUSES = {"new", "confirmed", "completed"}


def intervals_overlap(start_a: datetime, duration_a: int, start_b: datetime, duration_b: int) -> bool:
    end_a = start_a + timedelta(minutes=duration_a)
    end_b = start_b + timedelta(minutes=duration_b)
    return start_a < end_b and start_b < end_a


def has_doctor_conflict(appointments: list[Appointment], doctor_id: UUID, starts_at: datetime, duration_minutes: int) -> bool:
    return any(
        appointment.doctor_id == doctor_id
        and appointment.status in ACTIVE_STATUSES
        and intervals_overlap(appointment.starts_at, appointment.duration_minutes, starts_at, duration_minutes)
        for appointment in appointments
    )
