import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.admissions.models import AddOn, Admission, ProviderAssignment
from app.api.patients.models import Patient
from app.api.users.models import User


class AddOnRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def list_by_tenant(self, tenant_id: uuid.UUID) -> list[AddOn]:
        statement = (
            select(AddOn)
            .where(AddOn.tenant_id == tenant_id)
            .order_by(AddOn.due_at.asc().nullslast(), AddOn.created_at.desc())
        )
        return list(self.db.scalars(statement).all())

    def get_by_id(self, addon_id: uuid.UUID) -> AddOn | None:
        return self.db.get(AddOn, addon_id)

    def get_admission(self, admission_id: uuid.UUID) -> Admission | None:
        return self.db.get(Admission, admission_id)

    def get_patient(self, patient_id: uuid.UUID) -> Patient | None:
        return self.db.get(Patient, patient_id)

    def get_provider(self, provider_id: uuid.UUID | None) -> User | None:
        if provider_id is None:
            return None
        return self.db.get(User, provider_id)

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
