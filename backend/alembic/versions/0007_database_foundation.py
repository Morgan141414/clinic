"""Add additive idempotency and audit-event foundations.

Revision ID: 0007_database_foundation
Revises: 0006_smart_booking_workflow

This migration deliberately adds only nullable columns, indexes, unique
constraints, and a new table. Existing rows remain valid without backfill.
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


revision = "0007_database_foundation"
down_revision = "0006_smart_booking_workflow"
branch_labels = None
depends_on = None


def upgrade() -> None:
    uuid_type = postgresql.UUID(as_uuid=True)

    # Nullable by design: existing callers and historical rows continue to
    # work until API/service layers begin supplying idempotency keys.
    op.add_column(
        "public_booking_requests",
        sa.Column("idempotency_key", sa.String(length=128), nullable=True),
    )
    op.add_column(
        "smart_booking_requests",
        sa.Column("idempotency_key", sa.String(length=128), nullable=True),
    )
    op.create_unique_constraint(
        "uq_public_booking_requests_clinic_idempotency_key",
        "public_booking_requests",
        ["clinic_id", "idempotency_key"],
    )
    op.create_unique_constraint(
        "uq_smart_booking_requests_clinic_idempotency_key",
        "smart_booking_requests",
        ["clinic_id", "idempotency_key"],
    )

    op.create_table(
        "audit_events",
        sa.Column("id", uuid_type, primary_key=True),
        sa.Column(
            "clinic_id",
            uuid_type,
            sa.ForeignKey("clinics.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column(
            "actor_user_id",
            uuid_type,
            sa.ForeignKey("users.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column("event_type", sa.String(length=100), nullable=False),
        sa.Column("entity_type", sa.String(length=80), nullable=False),
        sa.Column("entity_id", uuid_type, nullable=True),
        sa.Column("event_key", sa.String(length=180), nullable=True),
        sa.Column("request_id", sa.String(length=128), nullable=True),
        sa.Column("metadata", sa.JSON(), nullable=False, server_default=sa.text("'{}'")),
        sa.Column("occurred_at", sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint(
            "clinic_id",
            "event_key",
            name="uq_audit_events_clinic_event_key",
        ),
    )
    op.create_index("ix_audit_events_clinic_id", "audit_events", ["clinic_id"])
    op.create_index(
        "ix_audit_events_clinic_occurred",
        "audit_events",
        ["clinic_id", "occurred_at"],
    )
    op.create_index(
        "ix_audit_events_entity_occurred",
        "audit_events",
        ["entity_type", "entity_id", "occurred_at"],
    )
    op.create_index(
        "ix_audit_events_actor_occurred",
        "audit_events",
        ["actor_user_id", "occurred_at"],
    )


def downgrade() -> None:
    # Downgrading removes newly-created audit/idempotency data. Do not run
    # this in production without an export and explicit approval.
    op.drop_index("ix_audit_events_actor_occurred", table_name="audit_events")
    op.drop_index("ix_audit_events_entity_occurred", table_name="audit_events")
    op.drop_index("ix_audit_events_clinic_occurred", table_name="audit_events")
    op.drop_index("ix_audit_events_clinic_id", table_name="audit_events")
    op.drop_table("audit_events")
    op.drop_constraint(
        "uq_smart_booking_requests_clinic_idempotency_key",
        "smart_booking_requests",
        type_="unique",
    )
    op.drop_constraint(
        "uq_public_booking_requests_clinic_idempotency_key",
        "public_booking_requests",
        type_="unique",
    )
    op.drop_column("smart_booking_requests", "idempotency_key")
    op.drop_column("public_booking_requests", "idempotency_key")
