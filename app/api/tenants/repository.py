import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.admissions.models import Admission, CustodialPatient, PatientCensus
from app.api.patients.models import Patient
from app.api.tenants.models import Tenant


class TenantRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def list_active(self) -> list[Tenant]:
        statement = (
            select(Tenant)
            .where(Tenant.is_active.is_(True), Tenant.deleted_at.is_(None))
            .order_by(Tenant.name)
        )
        return list(self.db.scalars(statement).all())

    def get_by_id(self, tenant_id: uuid.UUID) -> Tenant | None:
        statement = select(Tenant).where(
            Tenant.id == tenant_id,
            Tenant.deleted_at.is_(None),
        )
        return self.db.scalar(statement)

    def get_by_code(self, code: str) -> Tenant | None:
        statement = select(Tenant).where(
            Tenant.code == code,
            Tenant.deleted_at.is_(None),
        )
        return self.db.scalar(statement)

    def list_csr_patients(self, tenant_id: uuid.UUID) -> list[tuple[CustodialPatient, Patient]]:
        statement = (
            select(CustodialPatient, Patient)
            .join(Patient, Patient.id == CustodialPatient.patient_id)
            .where(
                CustodialPatient.tenant_id == tenant_id,
                CustodialPatient.is_active.is_(True),
            )
            .order_by(Patient.last_name, Patient.first_name)
        )
        return list(self.db.execute(statement).all())

    def list_custodial_integrated(
        self,
        tenant_id: uuid.UUID,
    ) -> list[tuple[PatientCensus, Patient, Admission]]:
        statement = (
            select(PatientCensus, Patient, Admission)
            .join(Patient, Patient.id == PatientCensus.patient_id)
            .join(Admission, Admission.id == PatientCensus.admission_id)
            .where(
                PatientCensus.tenant_id == tenant_id,
                PatientCensus.is_active.is_(True),
            )
            .order_by(Patient.last_name, Patient.first_name)
        )
        return list(self.db.execute(statement).all())
