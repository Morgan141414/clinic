from __future__ import annotations

from uuid import UUID, uuid4

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from ..models.domain import Diagnosis, MedicalRecordVersion, Patient, ToothState, ToothSurfaceState
from ..schemas import MedicalRecordVersion as MedicalRecordVersionSchema
from ..schemas import MedicalRecordVersionCreate


class MedicalRecordService:
    """Append-only medical record writer scoped to one clinic."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def list_versions(self, patient_id: UUID, clinic_id: UUID) -> list[MedicalRecordVersionSchema]:
        result = await self.session.execute(
            select(MedicalRecordVersion)
            .where(
                MedicalRecordVersion.patient_id == patient_id,
                MedicalRecordVersion.clinic_id == clinic_id,
            )
            .options(
                selectinload(MedicalRecordVersion.diagnoses),
                selectinload(MedicalRecordVersion.tooth_states).selectinload(ToothState.surfaces),
            )
            .order_by(MedicalRecordVersion.version.desc())
        )
        return [self._to_schema(version) for version in result.scalars().all()]

    async def create_version(
        self,
        *,
        patient_id: UUID,
        clinic_id: UUID,
        author_user_id: UUID,
        payload: MedicalRecordVersionCreate,
    ) -> MedicalRecordVersionSchema:
        patient = await self.session.scalar(
            select(Patient)
            .where(Patient.id == patient_id, Patient.clinic_id == clinic_id)
            .with_for_update()
        )
        if patient is None:
            raise LookupError("Patient not found")

        latest = await self.session.scalar(
            select(MedicalRecordVersion)
            .where(
                MedicalRecordVersion.patient_id == patient_id,
                MedicalRecordVersion.clinic_id == clinic_id,
            )
            .order_by(MedicalRecordVersion.version.desc())
            .limit(1)
        )
        version = MedicalRecordVersion(
            id=uuid4(),
            clinic_id=clinic_id,
            patient_id=patient_id,
            version=(latest.version + 1) if latest else 1,
            author_user_id=author_user_id,
            previous_version_id=latest.id if latest else None,
            change_reason=payload.change_reason,
        )
        version.diagnoses = [
            Diagnosis(
                id=uuid4(),
                clinic_id=clinic_id,
                patient_id=patient_id,
                code=item.code,
                name=item.name,
                note=item.note,
                created_by_id=author_user_id,
            )
            for item in payload.diagnoses
        ]
        version.tooth_states = [
            ToothState(
                id=uuid4(),
                clinic_id=clinic_id,
                patient_id=patient_id,
                tooth=item.tooth,
                condition=item.condition,
                note=item.note,
                recorded_by_id=author_user_id,
                surfaces=[
                    ToothSurfaceState(id=uuid4(), surface=surface.surface, condition=surface.condition)
                    for surface in item.surfaces
                ],
            )
            for item in payload.teeth
        ]
        self.session.add(version)
        await self.session.commit()
        await self.session.refresh(version, attribute_names=["diagnoses", "tooth_states"])
        return self._to_schema(version)

    @staticmethod
    def _to_schema(version: MedicalRecordVersion) -> MedicalRecordVersionSchema:
        return MedicalRecordVersionSchema(
            id=version.id,
            patient_id=version.patient_id,
            version=version.version,
            author_user_id=version.author_user_id,
            previous_version_id=version.previous_version_id,
            change_reason=version.change_reason,
            changed_at=version.changed_at,
            diagnoses=[
                {
                    "id": diagnosis.id,
                    "code": diagnosis.code,
                    "name": diagnosis.name,
                    "note": diagnosis.note,
                    "created_by_id": diagnosis.created_by_id,
                    "created_at": diagnosis.created_at,
                }
                for diagnosis in version.diagnoses
            ],
            teeth=[
                {
                    "tooth": tooth.tooth,
                    "condition": tooth.condition,
                    "note": tooth.note,
                    "surfaces": [
                        {"surface": surface.surface, "condition": surface.condition}
                        for surface in tooth.surfaces
                    ],
                }
                for tooth in version.tooth_states
            ],
        )
