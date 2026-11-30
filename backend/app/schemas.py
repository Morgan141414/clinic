from datetime import date, datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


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


ToothCondition = Literal["healthy", "caries", "pulpitis", "filling", "crown", "missing", "needs_treatment"]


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


class GBDflLookupRequest(DemoModel):
    iin: str = Field(pattern=r"^\d{12}$", description="Demo-only placeholder IIN; never sent to a real government service.")


class GBDflPerson(DemoModel):
    iin: str
    display_name: str
    available: bool = False
    source: Literal["mock"] = "mock"
