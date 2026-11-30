from datetime import datetime, timezone
from unittest.mock import AsyncMock
from uuid import UUID, uuid4

from fastapi.testclient import TestClient

from backend.app.api import settings as api_settings
from backend.app.auth_api import get_domain_scope
from backend.app.db.session import get_db_session
from backend.app.main import app
from backend.app.repositories import AppointmentRepository, DoctorRepository, PatientRepository
from backend.app.schemas import Appointment, Doctor, Patient
from backend.app.security import AuthenticatedUser


client = TestClient(app)

DEMO_PATIENT_ID = "11111111-1111-4111-8111-111111111111"
DEMO_DOCTOR_ID = "22222222-2222-4222-8222-222222222222"


def test_list_patients_returns_demo_patient() -> None:
    response = client.get("/api/v1/patients")

    assert response.status_code == 200
    patients = response.json()
    assert len(patients) >= 1
    assert any(patient["id"] == DEMO_PATIENT_ID for patient in patients)
    assert all(patient["status"] == "demo" for patient in patients)


def test_create_conflicting_appointment_returns_conflict() -> None:
    starts_at = datetime(2030, 1, 2, 10, 0, tzinfo=timezone.utc).isoformat()
    payload = {
        "patient_id": DEMO_PATIENT_ID,
        "doctor_id": DEMO_DOCTOR_ID,
        "starts_at": starts_at,
        "duration_minutes": 60,
    }

    first_response = client.post("/api/v1/appointments", json=payload)
    second_response = client.post("/api/v1/appointments", json=payload)

    assert first_response.status_code == 201
    assert second_response.status_code == 409
    assert second_response.json()["detail"] == "Doctor already has an appointment at this time"


def test_get_odontogram_returns_fdi_demo_state() -> None:
    response = client.get(f"/api/v1/patients/{DEMO_PATIENT_ID}/odontogram")

    assert response.status_code == 200
    odontogram = response.json()
    assert odontogram["patient_id"] == DEMO_PATIENT_ID
    assert odontogram["notation"] == "FDI"
    assert odontogram["version"] == 1
    assert any(tooth["tooth"] == "16" for tooth in odontogram["teeth"])


def test_non_demo_patient_list_uses_postgres_repository_and_clinic_scope(monkeypatch) -> None:
    clinic_id = uuid4()
    patient = Patient(
        id=uuid4(),
        display_name="Synthetic Patient",
        birth_date=None,
        phone=None,
        status="active",
    )
    repository_list = AsyncMock(return_value=[patient])
    monkeypatch.setattr(PatientRepository, "list", repository_list)
    monkeypatch.setattr(api_settings, "demo_mode", False)
    app.dependency_overrides[get_domain_scope] = lambda: AuthenticatedUser(uuid4(), {"patients:read"}, clinic_id)
    app.dependency_overrides[get_db_session] = lambda: object()
    try:
        response = client.get("/api/v1/patients")
        assert response.status_code == 200
        assert response.json()[0]["id"] == str(patient.id)
        repository_list.assert_awaited_once()
        assert repository_list.await_args.args[1] == clinic_id
    finally:
        app.dependency_overrides.clear()
        monkeypatch.setattr(api_settings, "demo_mode", True)


def test_non_demo_patient_list_requires_permission() -> None:
    clinic_id = UUID("33333333-3333-4333-8333-333333333333")
    app.dependency_overrides[get_domain_scope] = lambda: AuthenticatedUser(uuid4(), {"appointments:read"}, clinic_id)
    try:
        response = client.get("/api/v1/patients")
        assert response.status_code == 403
    finally:
        app.dependency_overrides.clear()


def test_non_demo_doctors_and_appointments_use_scoped_repositories(monkeypatch) -> None:
    clinic_id = uuid4()
    doctor = Doctor(id=uuid4(), display_name="Synthetic Doctor", specialty="Dentistry", status="active")
    appointment = Appointment(
        id=uuid4(),
        patient_id=uuid4(),
        doctor_id=doctor.id,
        starts_at=datetime(2030, 1, 3, 10, tzinfo=timezone.utc),
        duration_minutes=60,
        status="new",
    )
    doctors = AsyncMock(return_value=[doctor])
    appointments = AsyncMock(return_value=[appointment])
    monkeypatch.setattr(DoctorRepository, "list", doctors)
    monkeypatch.setattr(AppointmentRepository, "list", appointments)
    monkeypatch.setattr(api_settings, "demo_mode", False)
    app.dependency_overrides[get_domain_scope] = lambda: AuthenticatedUser(uuid4(), {"doctors:read", "appointments:read"}, clinic_id)
    app.dependency_overrides[get_db_session] = lambda: object()
    try:
        assert client.get("/api/v1/doctors").status_code == 200
        assert client.get("/api/v1/appointments").status_code == 200
        assert doctors.await_args.args[1] == clinic_id
        assert appointments.await_args.args[1] == clinic_id
    finally:
        app.dependency_overrides.clear()
        monkeypatch.setattr(api_settings, "demo_mode", True)
