from datetime import datetime, timezone

from fastapi.testclient import TestClient

from backend.app.main import app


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
