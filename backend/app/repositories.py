from datetime import date, datetime, timezone
from uuid import UUID, uuid4

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from .schemas import Appointment, Doctor, Odontogram, Patient, TreatmentItem, TreatmentPlan, ToothState
from .models.domain import Appointment as AppointmentModel
from .models.domain import Doctor as DoctorModel
from .models.domain import Patient as PatientModel


DEMO_PATIENT_ID = UUID("11111111-1111-4111-8111-111111111111")
DEMO_DOCTOR_ID = UUID("22222222-2222-4222-8222-222222222222")


class InMemoryRepository:
    def __init__(self) -> None:
        self.patients = {
            DEMO_PATIENT_ID: Patient(
                id=DEMO_PATIENT_ID,
                display_name="Demo Patient",
                birth_date=date(1990, 1, 1),
                phone="+7 700 000 00 00",
                status="demo",
            )
        }
        self.doctors = {
            DEMO_DOCTOR_ID: Doctor(
                id=DEMO_DOCTOR_ID,
                display_name="Dr. Demo",
                specialty="General dentistry",
                status="demo",
            )
        }
        self.appointments: dict[UUID, Appointment] = {}
        self.treatment_plans: dict[UUID, TreatmentPlan] = {}
        self.odontograms = {
            DEMO_PATIENT_ID: Odontogram(
                patient_id=DEMO_PATIENT_ID,
                teeth=[ToothState(tooth="16", condition="needs_treatment", surfaces={"occlusal": "caries"})],
                version=1,
            )
        }

    def create_appointment(self, data: dict) -> Appointment:
        appointment = Appointment(id=uuid4(), status="new", **data)
        self.appointments[appointment.id] = appointment
        return appointment

    def create_treatment_plan(self, patient_id: UUID) -> TreatmentPlan:
        plan = TreatmentPlan(
            id=uuid4(), patient_id=patient_id,
            items=[TreatmentItem(procedure="Initial examination", price_kzt=0, status="planned")],
            total_kzt=0, paid_kzt=0,
        )
        self.treatment_plans[plan.id] = plan
        return plan


repository = InMemoryRepository()


class PatientRepository:
    @staticmethod
    async def list(session: AsyncSession, clinic_id: UUID) -> list[Patient]:
        result = await session.execute(
            select(PatientModel).where(PatientModel.clinic_id == clinic_id).order_by(PatientModel.display_name)
        )
        return [Patient.model_validate(patient) for patient in result.scalars().all()]

    @staticmethod
    async def get(session: AsyncSession, clinic_id: UUID, patient_id: UUID) -> Patient | None:
        result = await session.execute(
            select(PatientModel).where(
                PatientModel.id == patient_id,
                PatientModel.clinic_id == clinic_id,
            )
        )
        patient = result.scalar_one_or_none()
        return Patient.model_validate(patient) if patient else None


class DoctorRepository:
    @staticmethod
    async def list(session: AsyncSession, clinic_id: UUID) -> list[Doctor]:
        result = await session.execute(
            select(DoctorModel).where(DoctorModel.clinic_id == clinic_id).order_by(DoctorModel.display_name)
        )
        return [Doctor.model_validate(doctor) for doctor in result.scalars().all()]


class AppointmentRepository:
    @staticmethod
    async def list(session: AsyncSession, clinic_id: UUID) -> list[Appointment]:
        result = await session.execute(
            select(AppointmentModel)
            .where(AppointmentModel.clinic_id == clinic_id)
            .order_by(AppointmentModel.starts_at)
        )
        return [Appointment.model_validate(appointment) for appointment in result.scalars().all()]


class MockGBDFLProvider:
    async def get_person_by_iin(self, iin: str) -> dict:
        return {"iin": iin, "display_name": "Demo Person (not real)", "available": False, "source": "mock"}

    async def check_availability(self) -> bool:
        return False


gbdfl_provider = MockGBDFLProvider()
