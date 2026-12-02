"""Add Smart Booking status history and transactional notification outbox.

Revision ID: 0006_smart_booking_workflow
Revises: 0005_smart_booking_requests
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


revision = "0006_smart_booking_workflow"
down_revision = "0005_smart_booking_requests"
branch_labels = None
depends_on = None


def upgrade() -> None:
    uuid_type = postgresql.UUID(as_uuid=True)
    op.create_table(
        "smart_booking_status_history",
        sa.Column("id", uuid_type, primary_key=True),
        sa.Column("clinic_id", uuid_type, sa.ForeignKey("clinics.id", ondelete="RESTRICT"), nullable=False),
        sa.Column("booking_request_id", uuid_type, sa.ForeignKey("smart_booking_requests.id", ondelete="RESTRICT"), nullable=False),
        sa.Column("from_status", sa.String(length=20), nullable=True),
        sa.Column("to_status", sa.String(length=20), nullable=False),
        sa.Column("reason", sa.Text(), nullable=True),
        sa.Column("actor_user_id", uuid_type, sa.ForeignKey("users.id", ondelete="SET NULL"), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_smart_booking_status_history_clinic_id", "smart_booking_status_history", ["clinic_id"])
    op.create_index("ix_smart_booking_status_history_request_created", "smart_booking_status_history", ["booking_request_id", "created_at"])
    op.create_index("ix_smart_booking_status_history_clinic_created", "smart_booking_status_history", ["clinic_id", "created_at"])

    op.create_table(
        "notification_outbox",
        sa.Column("id", uuid_type, primary_key=True),
        sa.Column("clinic_id", uuid_type, sa.ForeignKey("clinics.id", ondelete="RESTRICT"), nullable=False),
        sa.Column("event_type", sa.String(length=100), nullable=False),
        sa.Column("entity_type", sa.String(length=80), nullable=False),
        sa.Column("entity_id", uuid_type, nullable=False),
        sa.Column("channel", sa.String(length=24), nullable=False, server_default="internal"),
        sa.Column("payload", sa.JSON(), nullable=False, server_default=sa.text("'{}'")),
        sa.Column("status", sa.String(length=16), nullable=False, server_default="pending"),
        sa.Column("available_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("attempts", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("processed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("last_error", sa.Text(), nullable=True),
        sa.Column("dedupe_key", sa.String(length=180), nullable=False),
        sa.UniqueConstraint("clinic_id", "dedupe_key", name="uq_notification_outbox_clinic_dedupe"),
    )
    op.create_index("ix_notification_outbox_clinic_id", "notification_outbox", ["clinic_id"])
    op.create_index("ix_notification_outbox_pending", "notification_outbox", ["status", "available_at"])


def downgrade() -> None:
    op.drop_index("ix_notification_outbox_pending", table_name="notification_outbox")
    op.drop_index("ix_notification_outbox_clinic_id", table_name="notification_outbox")
    op.drop_table("notification_outbox")
    op.drop_index("ix_smart_booking_status_history_clinic_created", table_name="smart_booking_status_history")
    op.drop_index("ix_smart_booking_status_history_request_created", table_name="smart_booking_status_history")
    op.drop_index("ix_smart_booking_status_history_clinic_id", table_name="smart_booking_status_history")
    op.drop_table("smart_booking_status_history")
