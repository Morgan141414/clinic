from datetime import date, datetime, timezone
import re
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator


class DemoModel(BaseModel):
    model_config = ConfigDict(extra="forbid", from_attributes=True)


class Patient(DemoModel):
    id: UUID
    display_name: str
    birth_date: date | None = None
    phone: str | None = None
    status: Literal["demo", "active"] = "active"


class Doctor(DemoModel):
    id: UUID
    display_name: str
    specialty: str
    status: Literal["demo", "active"] = "active"


AppointmentStatus = Literal["new", "confirmed", "completed", "cancelled", "no_show"]


class Appointment(DemoModel):
    id: UUID
    patient_id: UUID
    doctor_id: UUID
    starts_at: datetime
    duration_minutes: int = Field(ge=15, le=480)
    status: AppointmentStatus


class AppointmentCreate(DemoModel):
    patient_id: UUID
    doctor_id: UUID
    starts_at: datetime
    duration_minutes: int = Field(default=60, ge=15, le=480)


class PublicBookingContact(DemoModel):
    """Minimal contact data for a callback; no medical or identity fields."""

    name: str = Field(min_length=1, max_length=200)
    phone: str = Field(min_length=8, max_length=32)
    email: str | None = Field(default=None, max_length=320)

    @field_validator("name", "phone", "email", mode="before")
    @classmethod
    def strip_text(cls, value: object) -> object:
        return value.strip() if isinstance(value, str) else value

    @field_validator("phone")
    @classmethod
    def normalize_phone(cls, value: str) -> str:
        normalized = re.sub(r"[\s().-]", "", value)
        if normalized.startswith("00"):
            normalized = "+" + normalized[2:]
        if not re.fullmatch(r"\+?[1-9]\d{7,14}", normalized):
            raise ValueError("Phone must be an international number")
        return normalized

    @field_validator("email")
    @classmethod
    def validate_email(cls, value: str | None) -> str | None:
        if value is not None and not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", value):
            raise ValueError("Invalid email")
        return value.casefold() if value else value


class PublicBookingCreate(DemoModel):
    """Validated public request; extra fields reject IIN and diagnoses."""

    service: str = Field(min_length=1, max_length=120)
    doctor_id: UUID
    starts_at: datetime
    contact: PublicBookingContact
    consent_version: str = Field(min_length=1, max_length=64, pattern=r"^[A-Za-z0-9._-]+$")
    consent_text_hash: str = Field(pattern=r"^[0-9a-fA-F]{64}$")

    @field_validator("service", "consent_version", mode="before")
    @classmethod
    def strip_required_text(cls, value: object) -> object:
        return value.strip() if isinstance(value, str) else value

    @field_validator("starts_at")
    @classmethod
    def require_future_aware_time(cls, value: datetime) -> datetime:
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError("starts_at must include a timezone")
        if value <= datetime.now(timezone.utc):
            raise ValueError("starts_at must be in the future")
        return value.astimezone(timezone.utc)

    @field_validator("consent_text_hash")
    @classmethod
    def normalize_hash(cls, value: str) -> str:
        return value.casefold()


class PublicBookingAcknowledgement(DemoModel):
    """Non-enumerating acknowledgement returned to a public visitor."""

    reference: UUID
    status: Literal["received"] = "received"


SmartBookingScenario = Literal[
    "tooth_pain", "consultation", "implantation", "orthodontics",
    "aesthetics", "pediatric", "emergency", "unknown_request",
]


class SmartBookingCreate(DemoModel):
    scenario: SmartBookingScenario
    service_code: str | None = Field(default=None, max_length=120)
    contact: PublicBookingContact
    preferred_at: datetime | None = None
    answers: dict[str, object] = Field(default_factory=dict)
    selected_teeth: list[str] = Field(default_factory=list, max_length=32)
    consent_version: str = Field(min_length=1, max_length=64, pattern=r"^[A-Za-z0-9._-]+$")
    medical_consent: bool = False
    marketing_consent: bool = False

    @field_validator("selected_teeth")
    @classmethod
    def validate_teeth(cls, values: list[str]) -> list[str]:
        allowed = {f"{quadrant}{position}" for quadrant in range(1, 5) for position in range(1, 9)}
        normalized = list(dict.fromkeys(values))
        if any(tooth not in allowed for tooth in normalized):
            raise ValueError("selected_teeth must contain valid FDI permanent teeth")
        return normalized

    @field_validator("preferred_at")
    @classmethod
    def normalize_preferred_at(cls, value: datetime | None) -> datetime | None:
        if value is None:
            return value
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError("preferred_at must include a timezone")
        return value.astimezone(timezone.utc)


class SmartBookingResponse(DemoModel):
    id: UUID
    scenario: SmartBookingScenario
    service_code: str | None
    contact_name: str
    contact_phone: str
    contact_email: str | None
    preferred_at: datetime | None
    status: Literal["received", "in_review", "confirmed", "declined"]
    priority: Literal["normal", "high", "urgent"]
    answers: dict[str, object]
    selected_teeth: list[str]
    medical_consent: bool
    marketing_consent: bool
    created_at: datetime


class SmartBookingStatusUpdate(DemoModel):
    status: Literal["received", "in_review", "confirmed", "declined"]
    reason: str | None = Field(default=None, max_length=2000)


class TreatmentItem(DemoModel):
    procedure: str
    tooth: str | None = None
    price_kzt: int = Field(ge=0)
    status: Literal["planned", "approved", "completed"]


class TreatmentPlan(DemoModel):
    id: UUID
    patient_id: UUID
    items: list[TreatmentItem]
    total_kzt: int = Field(ge=0)
    paid_kzt: int = Field(ge=0)


ToothCondition = Literal[
    "healthy", "caries", "pulpitis", "periodontitis", "filling", "crown",
    "implant", "missing", "needs_treatment",
]
ToothSurface = Literal["occlusal", "mesial", "distal", "vestibular", "oral"]


class ToothState(DemoModel):
    tooth: str = Field(pattern=r"^(1[1-8]|2[1-8]|3[1-8]|4[1-8])$")
    condition: ToothCondition
    surfaces: dict[str, ToothCondition] = Field(default_factory=dict)
    note: str | None = None


class Odontogram(DemoModel):
    patient_id: UUID
    notation: Literal["FDI"] = "FDI"
    teeth: list[ToothState]
    version: int = Field(ge=1)


class ToothSurfaceState(DemoModel):
    surface: ToothSurface
    condition: ToothCondition


class MedicalToothState(DemoModel):
    tooth: str = Field(pattern=r"^(1[1-8]|2[1-8]|3[1-8]|4[1-8])$")
    condition: ToothCondition
    surfaces: list[ToothSurfaceState] = Field(default_factory=list)
    note: str | None = Field(default=None, max_length=4000)


class DiagnosisCreate(DemoModel):
    code: str = Field(min_length=1, max_length=64)
    name: str = Field(min_length=1, max_length=240)
    note: str | None = Field(default=None, max_length=4000)


class Diagnosis(DiagnosisCreate):
    id: UUID
    created_by_id: UUID
    created_at: datetime


class MedicalRecordVersionCreate(DemoModel):
    change_reason: str = Field(min_length=1, max_length=2000)
    diagnoses: list[DiagnosisCreate] = Field(default_factory=list)
    teeth: list[MedicalToothState] = Field(default_factory=list)


class MedicalRecordVersion(DemoModel):
    id: UUID
    patient_id: UUID
    version: int = Field(ge=1)
    author_user_id: UUID
    previous_version_id: UUID | None = None
    change_reason: str
    changed_at: datetime
    diagnoses: list[Diagnosis] = Field(default_factory=list)
    teeth: list[MedicalToothState] = Field(default_factory=list)


class GBDflLookupRequest(DemoModel):
    iin: str = Field(pattern=r"^\d{12}$", description="Demo-only placeholder IIN; never sent to a real government service.")


class GBDflPerson(DemoModel):
    iin: str
    display_name: str
    available: bool = False
    source: Literal["mock"] = "mock"
