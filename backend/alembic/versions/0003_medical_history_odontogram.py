"""Add append-only medical record versions and FDI odontogram state.

Revision ID: 0003_medical_history_odontogram
Revises: 0002_identity_foundation
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "0003_medical_history_odontogram"
down_revision = "0002_identity_foundation"
branch_labels = None
depends_on = None


def upgrade() -> None:
    uuid_type = postgresql.UUID(as_uuid=True)
    op.create_table(
        "medical_record_versions",
        sa.Column("id", uuid_type, primary_key=True),
        sa.Column("clinic_id", uuid_type, sa.ForeignKey("clinics.id", ondelete="RESTRICT"), nullable=False),
        sa.Column("patient_id", uuid_type, sa.ForeignKey("patients.id", ondelete="RESTRICT"), nullable=False),
        sa.Column("version", sa.Integer(), nullable=False),
        sa.Column("author_user_id", uuid_type, sa.ForeignKey("users.id", ondelete="RESTRICT"), nullable=False),
        sa.Column("previous_version_id", uuid_type, sa.ForeignKey("medical_record_versions.id", ondelete="RESTRICT"), nullable=True),
        sa.Column("change_reason", sa.Text(), nullable=False),
        sa.Column("changed_at", sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint("patient_id", "version", name="uq_medical_record_versions_patient_version"),
    )
    op.create_index("ix_medical_record_versions_clinic_id", "medical_record_versions", ["clinic_id"])
    op.create_index("ix_medical_record_versions_patient_id", "medical_record_versions", ["patient_id"])
    op.create_index("ix_medical_record_versions_clinic_patient", "medical_record_versions", ["clinic_id", "patient_id", "version"])

    op.create_table(
        "diagnoses",
        sa.Column("id", uuid_type, primary_key=True),
        sa.Column("clinic_id", uuid_type, sa.ForeignKey("clinics.id", ondelete="RESTRICT"), nullable=False),
        sa.Column("patient_id", uuid_type, sa.ForeignKey("patients.id", ondelete="RESTRICT"), nullable=False),
        sa.Column("record_version_id", uuid_type, sa.ForeignKey("medical_record_versions.id", ondelete="RESTRICT"), nullable=False),
        sa.Column("code", sa.String(length=64), nullable=False),
        sa.Column("name", sa.String(length=240), nullable=False),
        sa.Column("note", sa.Text(), nullable=True),
        sa.Column("created_by_id", uuid_type, sa.ForeignKey("users.id", ondelete="RESTRICT"), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_diagnoses_clinic_id", "diagnoses", ["clinic_id"])
    op.create_index("ix_diagnoses_patient_id", "diagnoses", ["patient_id"])
    op.create_index("ix_diagnoses_record_version_id", "diagnoses", ["record_version_id"])

    op.create_table(
        "tooth_states",
        sa.Column("id", uuid_type, primary_key=True),
        sa.Column("clinic_id", uuid_type, sa.ForeignKey("clinics.id", ondelete="RESTRICT"), nullable=False),
        sa.Column("patient_id", uuid_type, sa.ForeignKey("patients.id", ondelete="RESTRICT"), nullable=False),
        sa.Column("record_version_id", uuid_type, sa.ForeignKey("medical_record_versions.id", ondelete="RESTRICT"), nullable=False),
        sa.Column("tooth", sa.String(length=2), nullable=False),
        sa.Column("condition", sa.String(length=32), nullable=False),
        sa.Column("note", sa.Text(), nullable=True),
        sa.Column("recorded_by_id", uuid_type, sa.ForeignKey("users.id", ondelete="RESTRICT"), nullable=False),
        sa.Column("recorded_at", sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint("record_version_id", "tooth", name="uq_tooth_states_version_tooth"),
        sa.CheckConstraint("tooth ~ '^(1[1-8]|2[1-8]|3[1-8]|4[1-8])$'", name="ck_tooth_states_fdi_tooth"),
    )
    op.create_index("ix_tooth_states_clinic_id", "tooth_states", ["clinic_id"])
    op.create_index("ix_tooth_states_patient_id", "tooth_states", ["patient_id"])
    op.create_index("ix_tooth_states_record_version_id", "tooth_states", ["record_version_id"])

    op.create_table(
        "tooth_surface_states",
        sa.Column("id", uuid_type, primary_key=True),
        sa.Column("tooth_state_id", uuid_type, sa.ForeignKey("tooth_states.id", ondelete="RESTRICT"), nullable=False),
        sa.Column("surface", sa.String(length=16), nullable=False),
        sa.Column("condition", sa.String(length=32), nullable=False),
        sa.UniqueConstraint("tooth_state_id", "surface", name="uq_tooth_surface_states_tooth_surface"),
    )
    op.create_index("ix_tooth_surface_states_tooth_state_id", "tooth_surface_states", ["tooth_state_id"])


def downgrade() -> None:
    op.drop_index("ix_tooth_surface_states_tooth_state_id", table_name="tooth_surface_states")
    op.drop_table("tooth_surface_states")
    op.drop_index("ix_tooth_states_record_version_id", table_name="tooth_states")
    op.drop_index("ix_tooth_states_patient_id", table_name="tooth_states")
    op.drop_index("ix_tooth_states_clinic_id", table_name="tooth_states")
    op.drop_table("tooth_states")
    op.drop_index("ix_diagnoses_record_version_id", table_name="diagnoses")
    op.drop_index("ix_diagnoses_patient_id", table_name="diagnoses")
    op.drop_index("ix_diagnoses_clinic_id", table_name="diagnoses")
    op.drop_table("diagnoses")
    op.drop_index("ix_medical_record_versions_clinic_patient", table_name="medical_record_versions")
    op.drop_index("ix_medical_record_versions_patient_id", table_name="medical_record_versions")
    op.drop_index("ix_medical_record_versions_clinic_id", table_name="medical_record_versions")
    op.drop_table("medical_record_versions")
