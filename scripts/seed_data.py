"""Seed tenants, workflow statuses, admin user, and sample admissions."""

from __future__ import annotations

import uuid
from datetime import UTC, date, datetime, time, timedelta

from app.api.admissions.models import (
    Admission,
    CustodialPatient,
    Discharge,
    PatientCensus,
    ProviderAssignment,
    Rta,
    WorkflowStatus,
)
from app.api.patients.models import Patient
from app.api.rbac.models import Role, TenantUser
from app.api.tenants.models import Tenant
from app.api.users.models import User
from sqlalchemy import func, select

from app.config.database import SessionLocal
from app.utils.security import hash_password

TENANTS = [
    ("MPA", "Marin Post Acute"),
    ("RPA", "Ridgeway Post Acute"),
    ("SRPA", "Santa Rosa Post Acute"),
    ("SPA", "Sonoma Post Acute"),
    ("VPA", "Vineyard Post Acute"),
    ("TIB", "Tiburon Hills Care Center"),
]

ADMISSION_STATUSES = [
    ("new", "New", 1),
    ("provider_assigned", "Provider Assigned", 2),
    ("notes_ready", "Notes Ready", 3),
    ("transferred", "Transferred", 4),
    ("completed", "Completed", 5),
]


def seed() -> None:
    db = SessionLocal()
    try:
        if (db.scalar(select(func.count()).select_from(Tenant)) or 0) > 0:
            print("Seed skipped: data already exists")
            return

        tenant_ids: dict[str, uuid.UUID] = {}
        for code, name in TENANTS:
            tenant = Tenant(id=uuid.uuid4(), code=code, name=name)
            db.add(tenant)
            tenant_ids[code] = tenant.id

        status_ids: dict[str, uuid.UUID] = {}
        for code, label, sort_order in ADMISSION_STATUSES:
            status = WorkflowStatus(
                id=uuid.uuid4(),
                module="admission",
                code=code,
                label=label,
                sort_order=sort_order,
            )
            db.add(status)
            status_ids[code] = status.id

        admin = User(
            id=uuid.uuid4(),
            email="admin@farallonmed.com",
            password_hash=hash_password("Admin@12345"),
            first_name="Mark",
            last_name="Doe",
            user_type="admin",
        )
        provider = User(
            id=uuid.uuid4(),
            email="provider@farallonmed.com",
            password_hash=hash_password("Provider@123"),
            first_name="Alice",
            last_name="Johnson",
            user_type="provider",
        )
        nurse_practitioner = User(
            id=uuid.uuid4(),
            email="np@farallonmed.com",
            password_hash=hash_password("Nurse@123"),
            first_name="Emily",
            last_name="Carter",
            user_type="nurse_practitioner",
        )
        db.add_all([admin, provider, nurse_practitioner])

        admin_role = Role(id=uuid.uuid4(), name="Admin", description="System administrator")
        db.add(admin_role)
        db.flush()

        for tenant_id in tenant_ids.values():
            db.add(
                TenantUser(
                    id=uuid.uuid4(),
                    tenant_id=tenant_id,
                    user_id=admin.id,
                    role_id=admin_role.id,
                )
            )

        sample_patients = [
            ("Richard", "Thomas", date(1940, 12, 12), "MPA", "Memorial Hospital", "new", provider.id),
            ("Susan", "Clark", date(1945, 3, 18), "MPA", "Sunset Valley Clinic", "provider_assigned", provider.id),
            ("Michael", "Brown", date(1938, 7, 22), "RPA", "Marin Health", "notes_ready", provider.id),
        ]

        for index, (first, last, dob, tenant_code, hospital, status_code, provider_id) in enumerate(
            sample_patients,
            start=1,
        ):
            patient = Patient(
                id=uuid.uuid4(),
                first_name=first,
                last_name=last,
                dob=dob,
                mrn=f"MRN-{100 + index}",
            )
            db.add(patient)
            db.flush()

            admission_dt = datetime.combine(
                date(2026, 6, 2) - timedelta(days=index),
                time(9, 0),
                tzinfo=UTC,
            )
            admission = Admission(
                id=uuid.uuid4(),
                admission_number=f"ADM-{100 + index}",
                tenant_id=tenant_ids[tenant_code],
                patient_id=patient.id,
                admission_date=admission_dt,
                discharging_hospital=hospital,
                status_id=status_ids[status_code],
                first_visit_due_at=admission_dt + timedelta(hours=72),
                physician_visit_due_at=admission_dt + timedelta(days=30),
                created_by=admin.id,
                notes_ready=status_code == "notes_ready",
            )
            db.add(admission)
            db.flush()

            if provider_id:
                db.add(
                    ProviderAssignment(
                        id=uuid.uuid4(),
                        admission_id=admission.id,
                        provider_id=provider_id,
                        assigned_by=admin.id,
                        is_current=True,
                    )
                )

            if index == 2:
                admission.status_id = status_ids["transferred"]
                db.add(
                    Rta(
                        id=uuid.uuid4(),
                        admission_id=admission.id,
                        rta_date=datetime.combine(date(2026, 6, 1), time(14, 30), tzinfo=UTC),
                        reason="Acute respiratory distress",
                        status="hospitalized",
                        hospitalized_at=datetime.combine(
                            date(2026, 6, 1),
                            time(14, 30),
                            tzinfo=UTC,
                        ),
                    )
                )

        completed_patient = Patient(
            id=uuid.uuid4(),
            first_name="Eleanor",
            last_name="Davis",
            dob=date(1942, 4, 9),
            mrn="MRN-200",
        )
        db.add(completed_patient)
        db.flush()

        completed_admission_dt = datetime.combine(date(2026, 5, 20), time(9, 0), tzinfo=UTC)
        completed_admission = Admission(
            id=uuid.uuid4(),
            admission_number="ADM-200",
            tenant_id=tenant_ids["MPA"],
            patient_id=completed_patient.id,
            admission_date=completed_admission_dt,
            discharging_hospital="Memorial Hospital",
            status_id=status_ids["completed"],
            first_visit_due_at=completed_admission_dt + timedelta(hours=72),
            physician_visit_due_at=completed_admission_dt + timedelta(days=30),
            created_by=admin.id,
            notes_ready=True,
        )
        db.add(completed_admission)
        db.flush()

        db.add(
            ProviderAssignment(
                id=uuid.uuid4(),
                admission_id=completed_admission.id,
                provider_id=provider.id,
                assigned_by=admin.id,
                is_current=True,
            )
        )
        db.add(
            PatientCensus(
                id=uuid.uuid4(),
                tenant_id=tenant_ids["MPA"],
                patient_id=completed_patient.id,
                admission_id=completed_admission.id,
                active_provider_id=provider.id,
                comments="Post-op knee arthroplasty. Scheduled for physical therapy.",
                pending_clinical="Obtain surgical report from hospital",
                skills_needed="Aggressive physical therapy, pain monitor",
                disposition="Discharge home with home health service",
                current_status="active",
                is_active=True,
            )
        )
        db.add(
            CustodialPatient(
                id=uuid.uuid4(),
                tenant_id=tenant_ids["MPA"],
                patient_id=completed_patient.id,
                primary_insurance="Medicare Part A & B",
                secondary_insurance="BlueCross Advantage",
                date_reviewed=date(2026, 5, 28),
                enrollment_status="enrolled",
                ccm_start_date=date(2026, 1, 15),
                last_ccm=date(2026, 5, 20),
                is_active=True,
            )
        )

        db.commit()
        print("Seed completed successfully")
        print("Admin login: admin@farallonmed.com / Admin@12345")
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed()
