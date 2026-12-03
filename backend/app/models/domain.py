from datetime import date, datetime, timezone
from enum import StrEnum
from uuid import UUID, uuid4

from sqlalchemy import Boolean, CheckConstraint, Column, Date, DateTime, ForeignKey, Index, Integer, JSON, String, Table, Text, UniqueConstraint, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..db.base import Base


class AppointmentStatus(StrEnum):
    NEW = "new"
    CONFIRMED = "confirmed"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    NO_SHOW = "no_show"


class PublicBookingStatus(StrEnum):
    """Lifecycle of a request submitted by an unauthenticated visitor."""

    RECEIVED = "received"
    CONFIRMED = "confirmed"
    DECLINED = "declined"


class SmartBookingStatus(StrEnum):
    RECEIVED = "received"
    IN_REVIEW = "in_review"
    CONFIRMED = "confirmed"
    DECLINED = "declined"


class AuditEvent(Base):
    """Append-only domain audit event envelope.

    Payload is intentionally JSON metadata, not a replacement for the
    immutable clinical record.  Writers should only insert rows and must not
    update or delete them in application code.
    """

    __tablename__ = "audit_events"
    __table_args__ = (
        Index("ix_audit_events_clinic_occurred", "clinic_id", "occurred_at"),
        Index("ix_audit_events_entity_occurred", "entity_type", "entity_id", "occurred_at"),
        Index("ix_audit_events_actor_occurred", "actor_user_id", "occurred_at"),
        UniqueConstraint("clinic_id", "event_key", name="uq_audit_events_clinic_event_key"),
    )

    id: Mapped[UUID] = mapped_column(Uuid, primary_key=True, default=uuid4)
    clinic_id: Mapped[UUID] = mapped_column(Uuid, ForeignKey("clinics.id", ondelete="RESTRICT"), nullable=False, index=True)
    actor_user_id: Mapped[UUID | None] = mapped_column(Uuid, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    event_type: Mapped[str] = mapped_column(String(100), nullable=False)
    entity_type: Mapped[str] = mapped_column(String(80), nullable=False)
    entity_id: Mapped[UUID | None] = mapped_column(Uuid, nullable=True)
    event_key: Mapped[str | None] = mapped_column(String(180), nullable=True)
    request_id: Mapped[str | None] = mapped_column(String(128), nullable=True)
    event_metadata: Mapped[dict] = mapped_column("metadata", JSON, default=dict, nullable=False)
    occurred_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)


class Clinic(Base):
    __tablename__ = "clinics"
    id: Mapped[UUID] = mapped_column(Uuid, primary_key=True, default=uuid4)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    timezone: Mapped[str] = mapped_column(String(64), default="Asia/Almaty", nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)


user_roles = Table(
    "user_roles",
    Base.metadata,
    Column("user_id", Uuid, ForeignKey("users.id", ondelete="CASCADE"), primary_key=True),
    Column("role_id", Uuid, ForeignKey("roles.id", ondelete="CASCADE"), primary_key=True),
)

role_permissions = Table(
    "role_permissions",
    Base.metadata,
    Column("role_id", Uuid, ForeignKey("roles.id", ondelete="CASCADE"), primary_key=True),
    Column("permission_id", Uuid, ForeignKey("permissions.id", ondelete="CASCADE"), primary_key=True),
)


class User(Base):
    __tablename__ = "users"
    id: Mapped[UUID] = mapped_column(Uuid, primary_key=True, default=uuid4)
    clinic_id: Mapped[UUID] = mapped_column(Uuid, ForeignKey("clinics.id", ondelete="RESTRICT"), nullable=False, index=True)
    email: Mapped[str] = mapped_column(String(320), unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    roles: Mapped[list["Role"]] = relationship(secondary=user_roles, back_populates="users")


class Role(Base):
    __tablename__ = "roles"
    id: Mapped[UUID] = mapped_column(Uuid, primary_key=True, default=uuid4)
    name: Mapped[str] = mapped_column(String(64), unique=True)
    users: Mapped[list[User]] = relationship(secondary=user_roles, back_populates="roles")
    permissions: Mapped[list["Permission"]] = relationship(secondary=role_permissions, back_populates="roles")


class Permission(Base):
    __tablename__ = "permissions"
    id: Mapped[UUID] = mapped_column(Uuid, primary_key=True, default=uuid4)
    name: Mapped[str] = mapped_column(String(128), unique=True)
    roles: Mapped[list[Role]] = relationship(secondary=role_permissions, back_populates="permissions")


class RefreshSession(Base):
    __tablename__ = "refresh_sessions"
    id: Mapped[UUID] = mapped_column(Uuid, primary_key=True, default=uuid4)
    user_id: Mapped[UUID] = mapped_column(Uuid, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    token_hash: Mapped[str] = mapped_column(String(128), unique=True, index=True, nullable=False)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    revoked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    replaced_by_id: Mapped[UUID | None] = mapped_column(Uuid, ForeignKey("refresh_sessions.id", ondelete="SET NULL"), nullable=True)


class Patient(Base):
    __tablename__ = "patients"
    id: Mapped[UUID] = mapped_column(Uuid, primary_key=True, default=uuid4)
    clinic_id: Mapped[UUID] = mapped_column(Uuid, ForeignKey("clinics.id", ondelete="RESTRICT"), nullable=False, index=True)
    display_name: Mapped[str] = mapped_column(String(200))
    birth_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    phone: Mapped[str | None] = mapped_column(String(32), nullable=True)
    email: Mapped[str | None] = mapped_column(String(320), nullable=True)
    iin_encrypted: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    appointments: Mapped[list["Appointment"]] = relationship(back_populates="patient")


class Doctor(Base):
    __tablename__ = "doctors"
    id: Mapped[UUID] = mapped_column(Uuid, primary_key=True, default=uuid4)
    clinic_id: Mapped[UUID] = mapped_column(Uuid, ForeignKey("clinics.id", ondelete="RESTRICT"), nullable=False, index=True)
    display_name: Mapped[str] = mapped_column(String(200))
    specialty: Mapped[str] = mapped_column(String(160))
    user_id: Mapped[UUID | None] = mapped_column(Uuid, ForeignKey("users.id", ondelete="SET NULL"), nullable=True, unique=True)
    appointments: Mapped[list["Appointment"]] = relationship(back_populates="doctor")


class Appointment(Base):
    __tablename__ = "appointments"
    __table_args__ = (
        Index("ix_appointments_doctor_starts_at", "doctor_id", "starts_at"),
        Index("ix_appointments_patient_starts_at", "patient_id", "starts_at"),
        CheckConstraint("duration_minutes BETWEEN 15 AND 480", name="ck_appointments_duration_minutes"),
    )
    id: Mapped[UUID] = mapped_column(Uuid, primary_key=True, default=uuid4)
    clinic_id: Mapped[UUID] = mapped_column(Uuid, ForeignKey("clinics.id", ondelete="RESTRICT"), nullable=False, index=True)
    patient_id: Mapped[UUID] = mapped_column(Uuid, ForeignKey("patients.id", ondelete="RESTRICT"), nullable=False)
    doctor_id: Mapped[UUID] = mapped_column(Uuid, ForeignKey("doctors.id", ondelete="RESTRICT"), nullable=False)
    starts_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    duration_minutes: Mapped[int] = mapped_column(nullable=False)
    status: Mapped[AppointmentStatus] = mapped_column(String(20), default=AppointmentStatus.NEW, nullable=False)
    patient: Mapped[Patient] = relationship(back_populates="appointments")
    doctor: Mapped[Doctor] = relationship(back_populates="appointments")


class PublicBookingRequest(Base):
    """A pre-appointment request that contains no patient or clinical data.

    Public visitors are not turned into ``Patient`` records automatically.
    Staff can review this request and create/link a patient only inside an
    authenticated workflow after the clinic's identity and consent checks.
    """

    __tablename__ = "public_booking_requests"
    __table_args__ = (
        Index("ix_public_booking_requests_clinic_created", "clinic_id", "created_at"),
        Index("ix_public_booking_requests_doctor_starts_at", "doctor_id", "starts_at"),
        UniqueConstraint("clinic_id", "idempotency_key", name="uq_public_booking_requests_clinic_idempotency_key"),
        CheckConstraint(
            "status IN ('received', 'confirmed', 'declined')",
            name="ck_public_booking_requests_status",
        ),
    )

    id: Mapped[UUID] = mapped_column(Uuid, primary_key=True, default=uuid4)
    clinic_id: Mapped[UUID] = mapped_column(Uuid, ForeignKey("clinics.id", ondelete="RESTRICT"), nullable=False, index=True)
    service_code: Mapped[str] = mapped_column(String(120), nullable=False)
    doctor_id: Mapped[UUID] = mapped_column(Uuid, ForeignKey("doctors.id", ondelete="RESTRICT"), nullable=False)
    starts_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    contact_name: Mapped[str] = mapped_column(String(200), nullable=False)
    contact_phone: Mapped[str] = mapped_column(String(32), nullable=False)
    contact_email: Mapped[str | None] = mapped_column(String(320), nullable=True)
    status: Mapped[PublicBookingStatus] = mapped_column(String(20), default=PublicBookingStatus.RECEIVED, nullable=False)
    idempotency_key: Mapped[str | None] = mapped_column(String(128), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    consent: Mapped["PatientConsent"] = relationship(back_populates="booking_request", uselist=False, cascade="all, delete-orphan")


class SmartBookingRequest(Base):
    """Structured patient intake kept separate from the clinical record."""

    __tablename__ = "smart_booking_requests"
    __table_args__ = (
        Index("ix_smart_booking_requests_clinic_created", "clinic_id", "created_at"),
        Index("ix_smart_booking_requests_clinic_status", "clinic_id", "status"),
        UniqueConstraint("clinic_id", "idempotency_key", name="uq_smart_booking_requests_clinic_idempotency_key"),
        CheckConstraint(
            "status IN ('received', 'in_review', 'confirmed', 'declined')",
            name="ck_smart_booking_requests_status",
        ),
    )

    id: Mapped[UUID] = mapped_column(Uuid, primary_key=True, default=uuid4)
    clinic_id: Mapped[UUID] = mapped_column(Uuid, ForeignKey("clinics.id", ondelete="RESTRICT"), nullable=False, index=True)
    scenario: Mapped[str] = mapped_column(String(48), nullable=False, index=True)
    service_code: Mapped[str | None] = mapped_column(String(120), nullable=True)
    contact_name: Mapped[str] = mapped_column(String(200), nullable=False)
    contact_phone: Mapped[str] = mapped_column(String(32), nullable=False)
    contact_email: Mapped[str | None] = mapped_column(String(320), nullable=True)
    preferred_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    status: Mapped[SmartBookingStatus] = mapped_column(String(20), default=SmartBookingStatus.RECEIVED, nullable=False)
    priority: Mapped[str] = mapped_column(String(16), default="normal", nullable=False)
    answers: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    selected_teeth: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    consent_version: Mapped[str] = mapped_column(String(64), nullable=False)
    medical_consent: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    marketing_consent: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    idempotency_key: Mapped[str | None] = mapped_column(String(128), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)


class SmartBookingStatusHistory(Base):
    """Immutable audit trail for every Smart Booking lifecycle transition."""

    __tablename__ = "smart_booking_status_history"
    __table_args__ = (
        Index("ix_smart_booking_status_history_request_created", "booking_request_id", "created_at"),
        Index("ix_smart_booking_status_history_clinic_created", "clinic_id", "created_at"),
    )

    id: Mapped[UUID] = mapped_column(Uuid, primary_key=True, default=uuid4)
    clinic_id: Mapped[UUID] = mapped_column(Uuid, ForeignKey("clinics.id", ondelete="RESTRICT"), nullable=False, index=True)
    booking_request_id: Mapped[UUID] = mapped_column(Uuid, ForeignKey("smart_booking_requests.id", ondelete="RESTRICT"), nullable=False)
    from_status: Mapped[str | None] = mapped_column(String(20), nullable=True)
    to_status: Mapped[str] = mapped_column(String(20), nullable=False)
    reason: Mapped[str | None] = mapped_column(Text, nullable=True)
    actor_user_id: Mapped[UUID | None] = mapped_column(Uuid, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)


class NotificationOutbox(Base):
    """Transactional internal events waiting for a future notification worker."""

    __tablename__ = "notification_outbox"
    __table_args__ = (
        UniqueConstraint("clinic_id", "dedupe_key", name="uq_notification_outbox_clinic_dedupe"),
        Index("ix_notification_outbox_pending", "status", "available_at"),
    )

    id: Mapped[UUID] = mapped_column(Uuid, primary_key=True, default=uuid4)
    clinic_id: Mapped[UUID] = mapped_column(Uuid, ForeignKey("clinics.id", ondelete="RESTRICT"), nullable=False, index=True)
    event_type: Mapped[str] = mapped_column(String(100), nullable=False)
    entity_type: Mapped[str] = mapped_column(String(80), nullable=False)
    entity_id: Mapped[UUID] = mapped_column(Uuid, nullable=False)
    channel: Mapped[str] = mapped_column(String(24), default="internal", nullable=False)
    payload: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    status: Mapped[str] = mapped_column(String(16), default="pending", nullable=False)
    available_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    attempts: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    processed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    last_error: Mapped[str | None] = mapped_column(Text, nullable=True)
    dedupe_key: Mapped[str] = mapped_column(String(180), nullable=False)


class PatientConsent(Base):
    """Immutable consent receipt associated with a public booking request.

    Only the version and SHA-256 hash of the consent text are stored. The
    actual text is served by the public application and must be retained by
    the content/legal process separately; accepting arbitrary text from the
    client would make the receipt non-auditable.
    """

    __tablename__ = "patient_consents"
    __table_args__ = (
        UniqueConstraint("booking_request_id", name="uq_patient_consents_booking_request_id"),
        CheckConstraint("length(consent_version) BETWEEN 1 AND 64", name="ck_patient_consents_version_length"),
        CheckConstraint("consent_text_hash ~ '^[0-9a-fA-F]{64}$'", name="ck_patient_consents_sha256"),
        Index("ix_patient_consents_clinic_accepted", "clinic_id", "accepted_at"),
    )

    id: Mapped[UUID] = mapped_column(Uuid, primary_key=True, default=uuid4)
    clinic_id: Mapped[UUID] = mapped_column(Uuid, ForeignKey("clinics.id", ondelete="RESTRICT"), nullable=False, index=True)
    booking_request_id: Mapped[UUID] = mapped_column(Uuid, ForeignKey("public_booking_requests.id", ondelete="RESTRICT"), nullable=False)
    consent_version: Mapped[str] = mapped_column(String(64), nullable=False)
    consent_text_hash: Mapped[str] = mapped_column(String(64), nullable=False)
    accepted_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    booking_request: Mapped[PublicBookingRequest] = relationship(back_populates="consent")


class MedicalRecordVersion(Base):
    """Immutable clinical snapshot for a patient.

    There is deliberately no update/delete API for this entity.  A correction
    is represented by a new version that points to the previous version.
    """

    __tablename__ = "medical_record_versions"
    __table_args__ = (
        UniqueConstraint("patient_id", "version", name="uq_medical_record_versions_patient_version"),
        Index("ix_medical_record_versions_clinic_patient", "clinic_id", "patient_id", "version"),
    )

    id: Mapped[UUID] = mapped_column(Uuid, primary_key=True, default=uuid4)
    clinic_id: Mapped[UUID] = mapped_column(Uuid, ForeignKey("clinics.id", ondelete="RESTRICT"), nullable=False, index=True)
    patient_id: Mapped[UUID] = mapped_column(Uuid, ForeignKey("patients.id", ondelete="RESTRICT"), nullable=False, index=True)
    version: Mapped[int] = mapped_column(Integer, nullable=False)
    author_user_id: Mapped[UUID] = mapped_column(Uuid, ForeignKey("users.id", ondelete="RESTRICT"), nullable=False)
    previous_version_id: Mapped[UUID | None] = mapped_column(Uuid, ForeignKey("medical_record_versions.id", ondelete="RESTRICT"), nullable=True)
    change_reason: Mapped[str] = mapped_column(Text, nullable=False)
    changed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    diagnoses: Mapped[list["Diagnosis"]] = relationship(back_populates="record_version", cascade="all, delete-orphan")
    tooth_states: Mapped[list["ToothState"]] = relationship(back_populates="record_version", cascade="all, delete-orphan")


class Diagnosis(Base):
    __tablename__ = "diagnoses"

    id: Mapped[UUID] = mapped_column(Uuid, primary_key=True, default=uuid4)
    clinic_id: Mapped[UUID] = mapped_column(Uuid, ForeignKey("clinics.id", ondelete="RESTRICT"), nullable=False, index=True)
    patient_id: Mapped[UUID] = mapped_column(Uuid, ForeignKey("patients.id", ondelete="RESTRICT"), nullable=False, index=True)
    record_version_id: Mapped[UUID] = mapped_column(Uuid, ForeignKey("medical_record_versions.id", ondelete="RESTRICT"), nullable=False, index=True)
    code: Mapped[str] = mapped_column(String(64), nullable=False)
    name: Mapped[str] = mapped_column(String(240), nullable=False)
    note: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_by_id: Mapped[UUID] = mapped_column(Uuid, ForeignKey("users.id", ondelete="RESTRICT"), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    record_version: Mapped[MedicalRecordVersion] = relationship(back_populates="diagnoses")


class ToothState(Base):
    __tablename__ = "tooth_states"
    __table_args__ = (
        UniqueConstraint("record_version_id", "tooth", name="uq_tooth_states_version_tooth"),
        CheckConstraint("tooth ~ '^(1[1-8]|2[1-8]|3[1-8]|4[1-8])$'", name="ck_tooth_states_fdi_tooth"),
    )

    id: Mapped[UUID] = mapped_column(Uuid, primary_key=True, default=uuid4)
    clinic_id: Mapped[UUID] = mapped_column(Uuid, ForeignKey("clinics.id", ondelete="RESTRICT"), nullable=False, index=True)
    patient_id: Mapped[UUID] = mapped_column(Uuid, ForeignKey("patients.id", ondelete="RESTRICT"), nullable=False, index=True)
    record_version_id: Mapped[UUID] = mapped_column(Uuid, ForeignKey("medical_record_versions.id", ondelete="RESTRICT"), nullable=False, index=True)
    tooth: Mapped[str] = mapped_column(String(2), nullable=False)
    condition: Mapped[str] = mapped_column(String(32), nullable=False)
    note: Mapped[str | None] = mapped_column(Text, nullable=True)
    recorded_by_id: Mapped[UUID] = mapped_column(Uuid, ForeignKey("users.id", ondelete="RESTRICT"), nullable=False)
    recorded_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    record_version: Mapped[MedicalRecordVersion] = relationship(back_populates="tooth_states")
    surfaces: Mapped[list["ToothSurfaceState"]] = relationship(back_populates="tooth_state", cascade="all, delete-orphan")


class ToothSurfaceState(Base):
    __tablename__ = "tooth_surface_states"
    __table_args__ = (
        UniqueConstraint("tooth_state_id", "surface", name="uq_tooth_surface_states_tooth_surface"),
    )

    id: Mapped[UUID] = mapped_column(Uuid, primary_key=True, default=uuid4)
    tooth_state_id: Mapped[UUID] = mapped_column(Uuid, ForeignKey("tooth_states.id", ondelete="RESTRICT"), nullable=False, index=True)
    surface: Mapped[str] = mapped_column(String(16), nullable=False)
    condition: Mapped[str] = mapped_column(String(32), nullable=False)
    tooth_state: Mapped[ToothState] = relationship(back_populates="surfaces")
