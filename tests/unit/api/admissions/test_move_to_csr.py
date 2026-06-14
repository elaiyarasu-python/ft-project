"""CSR census creation when an admission moves from notes ready to CSR."""

import uuid
from datetime import UTC, date, datetime, time, timedelta

import pytest
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.admissions.models import (
    Admission,
    AdmissionNote,
    CustodialPatient,
    PatientCensus,
    ProviderAssignment,
    WorkflowStatus,
)
from app.api.admissions.repository import AdmissionRepository
from app.api.admissions.service import AdmissionService
from app.api.patients.models import Patient
from app.api.tenants.models import Tenant
from app.api.users.models import User


def _seed_statuses(db: Session) -> dict[str, WorkflowStatus]:
    statuses = [
        WorkflowStatus(module="admission", code="new", label="New", sort_order=1),
        WorkflowStatus(module="admission", code="provider_assigned", label="Provider Assigned", sort_order=2),
        WorkflowStatus(module="admission", code="notes_ready", label="Notes Ready", sort_order=3),
        WorkflowStatus(module="admission", code="completed", label="Completed", sort_order=5),
    ]
    db.add_all(statuses)
    db.flush()
    return {status.code: status for status in statuses}


def _seed_admission(db: Session, status_code: str) -> Admission:
    statuses = _seed_statuses(db)
    tenant = Tenant(id=uuid.uuid4(), code="MPA", name="Memorial", is_active=True)
    provider = User(
        id=uuid.uuid4(),
        email="provider@example.com",
        password_hash="hash",
        first_name="Pat",
        last_name="Provider",
        user_type="provider",
    )
    patient = Patient(
        id=uuid.uuid4(),
        first_name="Jane",
        last_name="Doe",
        dob=date(1940, 1, 1),
    )
    admission_dt = datetime.combine(date(2026, 6, 1), time(9, 0), tzinfo=UTC)
    admission = Admission(
        id=uuid.uuid4(),
        admission_number="ADM-900",
        tenant_id=tenant.id,
        patient_id=patient.id,
        admission_date=admission_dt,
        discharging_hospital="City Hospital",
        status_id=statuses[status_code].id,
        notes_ready=status_code == "notes_ready",
        first_visit_due_at=admission_dt + timedelta(hours=72),
        physician_visit_due_at=admission_dt + timedelta(days=30),
        created_by=provider.id,
    )
    db.add_all([tenant, provider, patient, admission])
    db.add(
        ProviderAssignment(
            admission_id=admission.id,
            provider_id=provider.id,
            assigned_by=provider.id,
            is_current=True,
        )
    )
    db.add(
        AdmissionNote(
            admission_id=admission.id,
            tenant_id=tenant.id,
            note_type="notes_ready",
            summary="Patient stable and ready for CSR review.",
            created_by=provider.id,
        )
    )
    db.commit()
    return admission


def test_move_to_csr_creates_patient_census_and_workspace_patient(db_session: Session) -> None:
    admission = _seed_admission(db_session, "notes_ready")
    service = AdmissionService(AdmissionRepository(db_session))

    result = service.move_to_csr(admission.id)

    assert result.status == "completed"

    census = db_session.scalar(
        select(PatientCensus).where(PatientCensus.admission_id == admission.id)
    )
    assert census is not None
    assert census.is_active is True
    assert census.current_status == "active"
    assert census.comments == "Patient stable and ready for CSR review."

    custodial = db_session.scalar(
        select(CustodialPatient).where(CustodialPatient.patient_id == admission.patient_id)
    )
    assert custodial is not None
    assert custodial.is_active is True
    assert custodial.enrollment_status == "pending"


def test_move_to_csr_requires_notes_ready_status(db_session: Session) -> None:
    admission = _seed_admission(db_session, "provider_assigned")
    service = AdmissionService(AdmissionRepository(db_session))

    with pytest.raises(ValueError, match="Notes Ready"):
        service.move_to_csr(admission.id)


def test_discharge_deactivates_csr_census(db_session: Session) -> None:
    admission = _seed_admission(db_session, "notes_ready")
    service = AdmissionService(AdmissionRepository(db_session))
    service.move_to_csr(admission.id)

    from app.api.admissions.schema import DischargeCreateSchema

    service.create_discharge(
        admission.id,
        DischargeCreateSchema(discharge_date=date(2026, 6, 10), disposition="Home"),
        created_by=db_session.scalar(select(User)),
    )

    census = db_session.scalar(
        select(PatientCensus).where(PatientCensus.admission_id == admission.id)
    )
    assert census is not None
    assert census.is_active is False
    assert census.current_status == "discharged"
    assert census.exited_at is not None
