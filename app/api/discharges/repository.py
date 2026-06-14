import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.admissions.models import Admission, Discharge, ProviderAssignment
from app.api.patients.models import Patient
from app.api.users.models import User


class DischargeRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def list_by_tenant(self, tenant_id: uuid.UUID) -> list[Discharge]:
        statement = (
            select(Discharge)
            .join(Admission, Discharge.admission_id == Admission.id)
            .where(
                Admission.tenant_id == tenant_id,
                Admission.deleted_at.is_(None),
            )
            .order_by(Discharge.created_at.desc())
        )
        return list(self.db.scalars(statement).all())

    def get_by_id(self, discharge_id: uuid.UUID) -> Discharge | None:
        return self.db.get(Discharge, discharge_id)

    def get_admission(self, admission_id: uuid.UUID) -> Admission | None:
        statement = select(Admission).where(
            Admission.id == admission_id,
            Admission.deleted_at.is_(None),
        )
        return self.db.scalar(statement)

    def get_patient(self, patient_id: uuid.UUID) -> Patient | None:
        return self.db.get(Patient, patient_id)

    def get_current_provider(self, admission_id: uuid.UUID) -> User | None:
        statement = (
            select(User)
            .join(ProviderAssignment, ProviderAssignment.provider_id == User.id)
            .where(
                ProviderAssignment.admission_id == admission_id,
                ProviderAssignment.is_current.is_(True),
            )
        )
        return self.db.scalar(statement)

    def save(self) -> None:
        self.db.commit()
