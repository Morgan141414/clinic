"""Add structured Smart Booking intake requests.

Revision ID: 0005_smart_booking_requests
Revises: 0004_public_booking_consents
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


revision = "0005_smart_booking_requests"
down_revision = "0004_public_booking_consents"
branch_labels = None
depends_on = None


def upgrade() -> None:
    uuid_type = postgresql.UUID(as_uuid=True)
    op.create_table(
        "smart_booking_requests",
        sa.Column("id", uuid_type, primary_key=True),
        sa.Column("clinic_id", uuid_type, sa.ForeignKey("clinics.id", ondelete="RESTRICT"), nullable=False),
        sa.Column("scenario", sa.String(length=48), nullable=False),
        sa.Column("service_code", sa.String(length=120), nullable=True),
        sa.Column("contact_name", sa.String(length=200), nullable=False),
        sa.Column("contact_phone", sa.String(length=32), nullable=False),
        sa.Column("contact_email", sa.String(length=320), nullable=True),
        sa.Column("preferred_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("status", sa.String(length=20), nullable=False, server_default="received"),
        sa.Column("priority", sa.String(length=16), nullable=False, server_default="normal"),
        sa.Column("answers", sa.JSON(), nullable=False, server_default=sa.text("'{}'")),
        sa.Column("selected_teeth", sa.JSON(), nullable=False, server_default=sa.text("'[]'")),
        sa.Column("consent_version", sa.String(length=64), nullable=False),
        sa.Column("medical_consent", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("marketing_consent", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint(
            "status IN ('received', 'in_review', 'confirmed', 'declined')",
            name="ck_smart_booking_requests_status",
        ),
    )
    op.create_index("ix_smart_booking_requests_clinic_id", "smart_booking_requests", ["clinic_id"])
    op.create_index("ix_smart_booking_requests_scenario", "smart_booking_requests", ["scenario"])
    op.create_index("ix_smart_booking_requests_clinic_created", "smart_booking_requests", ["clinic_id", "created_at"])
    op.create_index("ix_smart_booking_requests_clinic_status", "smart_booking_requests", ["clinic_id", "status"])


def downgrade() -> None:
    op.drop_index("ix_smart_booking_requests_clinic_status", table_name="smart_booking_requests")
    op.drop_index("ix_smart_booking_requests_clinic_created", table_name="smart_booking_requests")
    op.drop_index("ix_smart_booking_requests_scenario", table_name="smart_booking_requests")
    op.drop_index("ix_smart_booking_requests_clinic_id", table_name="smart_booking_requests")
    op.drop_table("smart_booking_requests")
