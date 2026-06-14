import uuid
from datetime import UTC, datetime, time

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.api.admissions.models import (
    Admission,
    AdmissionNote,
    CustodialPatient,
    Discharge,
    PatientCensus,
    ProviderAssignment,
    Rta,
    WorkflowStatus,
)
from app.api.patients.models import Patient
from app.api.users.models import User


class AdmissionRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_status_by_code(self, code: str) -> WorkflowStatus | None:
        statement = select(WorkflowStatus).where(
            WorkflowStatus.module == "admission",
            WorkflowStatus.code == code,
        )
        return self.db.scalar(statement)

    def get_next_admission_number(self) -> str:
        count = self.db.scalar(select(func.count()).select_from(Admission)) or 0
        return f"ADM-{101 + count}"

    def list_by_tenant(self, tenant_id: uuid.UUID) -> list[Admission]:
        statement = (
            select(Admission)
            .where(
                Admission.tenant_id == tenant_id,
                Admission.deleted_at.is_(None),
            )
            .order_by(Admission.admission_date.desc())
        )
        return list(self.db.scalars(statement).all())

    def get_by_id(self, admission_id: uuid.UUID) -> Admission | None:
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

    def get_status(self, status_id: uuid.UUID | None) -> WorkflowStatus | None:
        if status_id is None:
            return None
        return self.db.get(WorkflowStatus, status_id)

    def create_patient(self, patient: Patient) -> Patient:
        self.db.add(patient)
        self.db.flush()
        return patient

    def create_admission(self, admission: Admission) -> Admission:
        self.db.add(admission)
        self.db.commit()
        self.db.refresh(admission)
        return admission

    def save(self) -> None:
        self.db.commit()

    def flush(self) -> None:
        self.db.flush()

    def create_provider_assignment(self, assignment: ProviderAssignment) -> None:
        self.db.add(assignment)

    def create_admission_note(self, note: AdmissionNote) -> AdmissionNote:
        self.db.add(note)
        self.db.flush()
        return note

    def list_admission_notes(self, admission_id: uuid.UUID) -> list[AdmissionNote]:
        statement = (
            select(AdmissionNote)
            .where(AdmissionNote.admission_id == admission_id)
            .order_by(AdmissionNote.created_at.desc())
        )
        return list(self.db.scalars(statement).all())

    def get_user(self, user_id: uuid.UUID) -> User | None:
        return self.db.get(User, user_id)

    def create_rta(self, rta: Rta) -> Rta:
        self.db.add(rta)
        self.db.commit()
        self.db.refresh(rta)
        return rta

    def create_discharge(self, discharge: Discharge) -> Discharge:
        self.db.add(discharge)
        self.db.commit()
        self.db.refresh(discharge)
        return discharge

    def get_active_census_by_admission(self, admission_id: uuid.UUID) -> PatientCensus | None:
        statement = select(PatientCensus).where(
            PatientCensus.admission_id == admission_id,
            PatientCensus.is_active.is_(True),
        )
        return self.db.scalar(statement)

    def create_patient_census(self, census: PatientCensus) -> PatientCensus:
        self.db.add(census)
        self.db.flush()
        return census

    def get_latest_note_summary(
        self,
        admission_id: uuid.UUID,
        note_type: str,
    ) -> str | None:
        statement = (
            select(AdmissionNote.summary)
            .where(
                AdmissionNote.admission_id == admission_id,
                AdmissionNote.note_type == note_type,
            )
            .order_by(AdmissionNote.created_at.desc())
            .limit(1)
        )
        return self.db.scalar(statement)

    def get_active_custodial_patient(
        self,
        tenant_id: uuid.UUID,
        patient_id: uuid.UUID,
    ) -> CustodialPatient | None:
        statement = select(CustodialPatient).where(
            CustodialPatient.tenant_id == tenant_id,
            CustodialPatient.patient_id == patient_id,
            CustodialPatient.is_active.is_(True),
        )
        return self.db.scalar(statement)

    def create_custodial_patient(self, custodial: CustodialPatient) -> CustodialPatient:
        self.db.add(custodial)
        self.db.flush()
        return custodial

    def deactivate_active_census(
        self,
        admission_id: uuid.UUID,
        exit_status: str,
    ) -> PatientCensus | None:
        census = self.get_active_census_by_admission(admission_id)
        if census is None:
            return None

        census.is_active = False
        census.exited_at = datetime.now(UTC)
        census.current_status = exit_status
        self.db.flush()
        return census

    @staticmethod
    def combine_admission_datetime(admission_date, admission_time: str) -> datetime:
        hour, minute = admission_time.split(":")[:2]
        return datetime.combine(
            admission_date,
            time(int(hour), int(minute)),
            tzinfo=UTC,
        )
