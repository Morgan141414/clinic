from uuid import UUID

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from .auth_api import require_domain_permission
from .db.session import get_db_session
from .repositories import AppointmentRepository, DoctorRepository, PatientRepository, gbdfl_provider, repository
from .schemas import Appointment, AppointmentCreate, Doctor, GBDflLookupRequest, GBDflPerson, MedicalRecordVersion, MedicalRecordVersionCreate, Odontogram, Patient, TreatmentPlan
from .security import AuthenticatedUser
from .services.appointment_service import AppointmentConflictError, AppointmentService
from .services.appointments import has_doctor_conflict
from .services.medical_records import MedicalRecordService
from .core.config import settings

router = APIRouter()


def require_demo_mode() -> None:
    if not settings.demo_mode:
        raise HTTPException(status_code=503, detail="Demo API is disabled outside demo mode")


@router.get("/patients", response_model=list[Patient], tags=["patients"])
async def list_patients(
    scope: Annotated[AuthenticatedUser | None, Depends(require_domain_permission("patients:read"))],
    session: Annotated[AsyncSession, Depends(get_db_session)],
) -> list[Patient]:
    if scope is None:
        return list(repository.patients.values())
    return await PatientRepository.list(session, scope.clinic_id)


@router.get("/patients/{patient_id}", response_model=Patient, tags=["patients"])
async def get_patient(
    patient_id: UUID,
    scope: Annotated[AuthenticatedUser | None, Depends(require_domain_permission("patients:read"))],
    session: Annotated[AsyncSession, Depends(get_db_session)],
) -> Patient:
    if scope is None:
        patient = repository.patients.get(patient_id)
    else:
        patient = await PatientRepository.get(session, scope.clinic_id, patient_id)
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    return patient


@router.get("/doctors", response_model=list[Doctor], tags=["doctors"])
async def list_doctors(
    scope: Annotated[AuthenticatedUser | None, Depends(require_domain_permission("doctors:read"))],
    session: Annotated[AsyncSession, Depends(get_db_session)],
) -> list[Doctor]:
    if scope is None:
        return list(repository.doctors.values())
    return await DoctorRepository.list(session, scope.clinic_id)


@router.get("/appointments", response_model=list[Appointment], tags=["appointments"])
async def list_appointments(
    scope: Annotated[AuthenticatedUser | None, Depends(require_domain_permission("appointments:read"))],
    session: Annotated[AsyncSession, Depends(get_db_session)],
) -> list[Appointment]:
    if scope is None:
        return list(repository.appointments.values())
    return await AppointmentRepository.list(session, scope.clinic_id)


@router.post("/appointments", response_model=Appointment, status_code=status.HTTP_201_CREATED, tags=["appointments"])
async def create_appointment(
    payload: AppointmentCreate,
    scope: Annotated[AuthenticatedUser | None, Depends(require_domain_permission("appointments:write"))],
    session: Annotated[AsyncSession, Depends(get_db_session)],
) -> Appointment:
    if scope is None:
        if payload.patient_id not in repository.patients or payload.doctor_id not in repository.doctors:
            raise HTTPException(status_code=404, detail="Demo patient or doctor not found")
        if has_doctor_conflict(list(repository.appointments.values()), payload.doctor_id, payload.starts_at, payload.duration_minutes):
            raise HTTPException(status_code=409, detail="Doctor already has an appointment at this time")
        return repository.create_appointment(payload.model_dump())
    try:
        appointment = await AppointmentService(session).create(
            payload,
            clinic_id=scope.clinic_id,
            patient_id=payload.patient_id,
            doctor_id=payload.doctor_id,
        )
    except LookupError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error
    except AppointmentConflictError as error:
        raise HTTPException(status_code=409, detail=str(error)) from error
    return Appointment.model_validate(appointment)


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


@router.get("/patients/{patient_id}/medical-records", response_model=list[MedicalRecordVersion], tags=["medical-records"])
async def list_medical_records(
    patient_id: UUID,
    scope: Annotated[AuthenticatedUser | None, Depends(require_domain_permission("medical:read"))],
    session: Annotated[AsyncSession, Depends(get_db_session)],
) -> list[MedicalRecordVersion]:
    if scope is None:
        raise HTTPException(status_code=503, detail="Medical records require authenticated storage")
    return await MedicalRecordService(session).list_versions(patient_id, scope.clinic_id)


@router.post("/patients/{patient_id}/medical-records", response_model=MedicalRecordVersion, status_code=status.HTTP_201_CREATED, tags=["medical-records"])
async def create_medical_record(
    patient_id: UUID,
    payload: MedicalRecordVersionCreate,
    scope: Annotated[AuthenticatedUser | None, Depends(require_domain_permission("medical:write"))],
    session: Annotated[AsyncSession, Depends(get_db_session)],
) -> MedicalRecordVersion:
    if scope is None:
        raise HTTPException(status_code=503, detail="Medical records require authenticated storage")
    try:
        return await MedicalRecordService(session).create_version(
            patient_id=patient_id,
            clinic_id=scope.clinic_id,
            author_user_id=scope.id,
            payload=payload,
        )
    except LookupError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error


@router.post("/integrations/gbdfl/lookup", response_model=GBDflPerson, tags=["integrations"])
async def lookup_gbdfl(payload: GBDflLookupRequest) -> GBDflPerson:
    require_demo_mode()
    return GBDflPerson(**await gbdfl_provider.get_person_by_iin(payload.iin))
