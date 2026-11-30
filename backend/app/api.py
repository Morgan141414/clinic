from uuid import UUID

from fastapi import APIRouter, HTTPException, status

from .repositories import gbdfl_provider, repository
from .schemas import Appointment, AppointmentCreate, Doctor, GBDflLookupRequest, GBDflPerson, Odontogram, Patient, TreatmentPlan
from .services.appointments import has_doctor_conflict
from .core.config import settings

router = APIRouter()


def require_demo_mode() -> None:
    if not settings.demo_mode:
        raise HTTPException(status_code=503, detail="Demo API is disabled outside demo mode")


@router.get("/patients", response_model=list[Patient], tags=["patients"])
async def list_patients() -> list[Patient]:
    require_demo_mode()
    return list(repository.patients.values())


@router.get("/patients/{patient_id}", response_model=Patient, tags=["patients"])
async def get_patient(patient_id: UUID) -> Patient:
    require_demo_mode()
    patient = repository.patients.get(patient_id)
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    return patient


@router.get("/doctors", response_model=list[Doctor], tags=["doctors"])
async def list_doctors() -> list[Doctor]:
    require_demo_mode()
    return list(repository.doctors.values())


@router.get("/appointments", response_model=list[Appointment], tags=["appointments"])
async def list_appointments() -> list[Appointment]:
    require_demo_mode()
    return list(repository.appointments.values())


@router.post("/appointments", response_model=Appointment, status_code=status.HTTP_201_CREATED, tags=["appointments"])
async def create_appointment(payload: AppointmentCreate) -> Appointment:
    require_demo_mode()
    if payload.patient_id not in repository.patients or payload.doctor_id not in repository.doctors:
        raise HTTPException(status_code=404, detail="Demo patient or doctor not found")
    if has_doctor_conflict(list(repository.appointments.values()), payload.doctor_id, payload.starts_at, payload.duration_minutes):
        raise HTTPException(status_code=409, detail="Doctor already has an appointment at this time")
    return repository.create_appointment(payload.model_dump())


@router.get("/patients/{patient_id}/treatment-plans", response_model=list[TreatmentPlan], tags=["treatment-plans"])
async def list_treatment_plans(patient_id: UUID) -> list[TreatmentPlan]:
    require_demo_mode()
    return [plan for plan in repository.treatment_plans.values() if plan.patient_id == patient_id]


@router.post("/patients/{patient_id}/treatment-plans", response_model=TreatmentPlan, status_code=status.HTTP_201_CREATED, tags=["treatment-plans"])
async def create_treatment_plan(patient_id: UUID) -> TreatmentPlan:
    require_demo_mode()
    if patient_id not in repository.patients:
        raise HTTPException(status_code=404, detail="Patient not found")
    return repository.create_treatment_plan(patient_id)


@router.get("/patients/{patient_id}/odontogram", response_model=Odontogram, tags=["odontogram"])
async def get_odontogram(patient_id: UUID) -> Odontogram:
    require_demo_mode()
    odontogram = repository.odontograms.get(patient_id)
    if not odontogram:
        raise HTTPException(status_code=404, detail="Odontogram not found")
    return odontogram


@router.post("/integrations/gbdfl/lookup", response_model=GBDflPerson, tags=["integrations"])
async def lookup_gbdfl(payload: GBDflLookupRequest) -> GBDflPerson:
    require_demo_mode()
    return GBDflPerson(**await gbdfl_provider.get_person_by_iin(payload.iin))
