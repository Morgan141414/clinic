from uuid import UUID

from fastapi import APIRouter, HTTPException, status

from .repositories import gbdfl_provider, repository
from .schemas import Appointment, AppointmentCreate, Doctor, GBDflLookupRequest, GBDflPerson, Odontogram, Patient, TreatmentPlan

router = APIRouter()


@router.get("/patients", response_model=list[Patient], tags=["patients"])
async def list_patients() -> list[Patient]:
    return list(repository.patients.values())


@router.get("/patients/{patient_id}", response_model=Patient, tags=["patients"])
async def get_patient(patient_id: UUID) -> Patient:
    patient = repository.patients.get(patient_id)
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    return patient


@router.get("/doctors", response_model=list[Doctor], tags=["doctors"])
async def list_doctors() -> list[Doctor]:
    return list(repository.doctors.values())


@router.get("/appointments", response_model=list[Appointment], tags=["appointments"])
async def list_appointments() -> list[Appointment]:
    return list(repository.appointments.values())


@router.post("/appointments", response_model=Appointment, status_code=status.HTTP_201_CREATED, tags=["appointments"])
async def create_appointment(payload: AppointmentCreate) -> Appointment:
    if payload.patient_id not in repository.patients or payload.doctor_id not in repository.doctors:
        raise HTTPException(status_code=404, detail="Demo patient or doctor not found")
    for existing in repository.appointments.values():
        if existing.doctor_id == payload.doctor_id and existing.starts_at == payload.starts_at and existing.status not in {"cancelled", "no_show"}:
            raise HTTPException(status_code=409, detail="Doctor already has an appointment at this time")
    return repository.create_appointment(payload.model_dump())


@router.get("/patients/{patient_id}/treatment-plans", response_model=list[TreatmentPlan], tags=["treatment-plans"])
async def list_treatment_plans(patient_id: UUID) -> list[TreatmentPlan]:
    return [plan for plan in repository.treatment_plans.values() if plan.patient_id == patient_id]


@router.post("/patients/{patient_id}/treatment-plans", response_model=TreatmentPlan, status_code=status.HTTP_201_CREATED, tags=["treatment-plans"])
async def create_treatment_plan(patient_id: UUID) -> TreatmentPlan:
    if patient_id not in repository.patients:
        raise HTTPException(status_code=404, detail="Patient not found")
    return repository.create_treatment_plan(patient_id)


@router.get("/patients/{patient_id}/odontogram", response_model=Odontogram, tags=["odontogram"])
async def get_odontogram(patient_id: UUID) -> Odontogram:
    odontogram = repository.odontograms.get(patient_id)
    if not odontogram:
        raise HTTPException(status_code=404, detail="Odontogram not found")
    return odontogram


@router.post("/integrations/gbdfl/lookup", response_model=GBDflPerson, tags=["integrations"])
async def lookup_gbdfl(payload: GBDflLookupRequest) -> GBDflPerson:
    return GBDflPerson(**await gbdfl_provider.get_person_by_iin(payload.iin))
