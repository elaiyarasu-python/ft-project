import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.admissions.models import Admission, ProviderAssignment, Rta
from app.api.patients.models import Patient
from app.api.users.models import User


class RtaRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def list_by_tenant(self, tenant_id: uuid.UUID) -> list[Rta]:
        statement = (
            select(Rta)
            .join(Admission, Rta.admission_id == Admission.id)
            .where(
                Admission.tenant_id == tenant_id,
                Admission.deleted_at.is_(None),
            )
            .order_by(Rta.rta_date.desc())
        )
        return list(self.db.scalars(statement).all())

    def get_by_id(self, rta_id: uuid.UUID) -> Rta | None:
        return self.db.get(Rta, rta_id)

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
