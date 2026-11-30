"""Add public booking requests and immutable consent receipts.

Revision ID: 0004_public_booking_consents
Revises: 0003_medical_history_odontogram
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


revision = "0004_public_booking_consents"
down_revision = "0003_medical_history_odontogram"
branch_labels = None
depends_on = None


def upgrade() -> None:
    uuid_type = postgresql.UUID(as_uuid=True)
    op.create_table(
        "public_booking_requests",
        sa.Column("id", uuid_type, primary_key=True),
        sa.Column("clinic_id", uuid_type, sa.ForeignKey("clinics.id", ondelete="RESTRICT"), nullable=False),
        sa.Column("service_code", sa.String(length=120), nullable=False),
        sa.Column("doctor_id", uuid_type, sa.ForeignKey("doctors.id", ondelete="RESTRICT"), nullable=False),
        sa.Column("starts_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("contact_name", sa.String(length=200), nullable=False),
        sa.Column("contact_phone", sa.String(length=32), nullable=False),
        sa.Column("contact_email", sa.String(length=320), nullable=True),
        sa.Column("status", sa.String(length=20), nullable=False, server_default="received"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint(
            "status IN ('received', 'confirmed', 'declined')",
            name="ck_public_booking_requests_status",
        ),
    )
    op.create_index("ix_public_booking_requests_clinic_id", "public_booking_requests", ["clinic_id"])
    op.create_index(
        "ix_public_booking_requests_clinic_created",
        "public_booking_requests",
        ["clinic_id", "created_at"],
    )
    op.create_index(
        "ix_public_booking_requests_doctor_starts_at",
        "public_booking_requests",
        ["doctor_id", "starts_at"],
    )

    op.create_table(
        "patient_consents",
        sa.Column("id", uuid_type, primary_key=True),
        sa.Column("clinic_id", uuid_type, sa.ForeignKey("clinics.id", ondelete="RESTRICT"), nullable=False),
        sa.Column(
            "booking_request_id",
            uuid_type,
            sa.ForeignKey("public_booking_requests.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column("consent_version", sa.String(length=64), nullable=False),
        sa.Column("consent_text_hash", sa.String(length=64), nullable=False),
        sa.Column("accepted_at", sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint("booking_request_id", name="uq_patient_consents_booking_request_id"),
        sa.CheckConstraint(
            "length(consent_version) BETWEEN 1 AND 64",
            name="ck_patient_consents_version_length",
        ),
        sa.CheckConstraint(
            "consent_text_hash ~ '^[0-9a-fA-F]{64}$'",
            name="ck_patient_consents_sha256",
        ),
    )
    op.create_index("ix_patient_consents_clinic_id", "patient_consents", ["clinic_id"])
    op.create_index(
        "ix_patient_consents_clinic_accepted",
        "patient_consents",
        ["clinic_id", "accepted_at"],
    )


def downgrade() -> None:
    op.drop_index("ix_patient_consents_clinic_accepted", table_name="patient_consents")
    op.drop_index("ix_patient_consents_clinic_id", table_name="patient_consents")
    op.drop_table("patient_consents")
    op.drop_index("ix_public_booking_requests_doctor_starts_at", table_name="public_booking_requests")
    op.drop_index("ix_public_booking_requests_clinic_created", table_name="public_booking_requests")
    op.drop_index("ix_public_booking_requests_clinic_id", table_name="public_booking_requests")
    op.drop_table("public_booking_requests")
