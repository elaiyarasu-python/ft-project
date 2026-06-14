"""Seed admin config, add-ons, schedule entries, and communication tasks."""

from __future__ import annotations

import uuid
from datetime import UTC, date, datetime, time, timedelta

from sqlalchemy import func, select

from app.api.patients import models as patients_models  # noqa: F401
from app.api.patients.models import Patient  # noqa: F401
from app.api.tenants import models as tenants_models  # noqa: F401
from app.api.users import models as users_models  # noqa: F401
from app.api.rbac import models as rbac_models  # noqa: F401
from app.api.admissions import models as admissions_models  # noqa: F401
from app.api.admissions.models import AddOn, Admission, Task
from app.api.config import models as config_models  # noqa: F401
from app.api.config.models import (
    AuditLog,
    DropdownOption,
    Notification,
    NotificationSetting,
    ScheduleEntry,
    TenantModuleToggle,
    UserDeviceToken,
)
from app.api.tenants.models import Tenant
from app.api.users.models import User
from app.config.database import SessionLocal

DROPDOWN_OPTIONS = [
    ("discharge", "disposition", "Home with home health", "home_hh", 1),
    ("discharge", "disposition", "Home independently", "home_independent", 2),
    ("discharge", "disposition", "Assisted living", "assisted_living", 3),
    ("discharge", "disposition", "Another SNF", "another_snf", 4),
    ("rta", "reason", "Acute respiratory distress", "respiratory", 1),
    ("rta", "reason", "Chest pain", "chest_pain", 2),
    ("rta", "reason", "Fever / sepsis concern", "sepsis", 3),
    ("admission", "disposition", "Short-term rehab", "short_term_rehab", 1),
    ("admission", "disposition", "Long-term custodial", "long_term", 2),
]

NOTIFICATIONS = [
    ("visit_72h_24h", "72-hour visit reminder (24h before)", 24, "in_app"),
    ("visit_72h_4h", "72-hour visit urgent (4h before)", 4, "in_app"),
    ("physician_30d_7d", "30-day physician visit (7d before)", 168, "in_app"),
    ("csr_weekly", "Weekly CSR review reminder", 24, "email"),
]


def seed_config() -> None:
    db = SessionLocal()
    try:
        tenants = list(db.scalars(select(Tenant)).all())
        if not tenants:
            print("Config seed skipped: no tenants found")
            return

        provider = db.scalar(select(User).where(User.user_type == "provider"))
        admissions = list(db.scalars(select(Admission)).all())

        if (db.scalar(select(func.count()).select_from(DropdownOption)) or 0) == 0:
            for module, field_key, label, value, sort_order in DROPDOWN_OPTIONS:
                db.add(
                    DropdownOption(
                        id=uuid.uuid4(),
                        module=module,
                        field_key=field_key,
                        label=label,
                        value=value,
                        sort_order=sort_order,
                    )
                )

        if (db.scalar(select(func.count()).select_from(NotificationSetting)) or 0) == 0:
            for code, label, hours_before, channel in NOTIFICATIONS:
                db.add(
                    NotificationSetting(
                        id=uuid.uuid4(),
                        code=code,
                        label=label,
                        hours_before=hours_before,
                        channel=channel,
                    )
                )

        for tenant in tenants:
            if db.get(TenantModuleToggle, tenant.id) is None:
                db.add(
                    TenantModuleToggle(
                        tenant_id=tenant.id,
                        chat_enabled=tenant.code != "SPA",
                    )
                )

        if provider and (db.scalar(select(func.count()).select_from(ScheduleEntry)) or 0) == 0:
            week_start = date.today() - timedelta(days=date.today().weekday())
            for offset, group in enumerate(["MPA / RPA", "SRPA", "SPA / VPA", "MPA", "RPA", "Off", "On-call"]):
                db.add(
                    ScheduleEntry(
                        id=uuid.uuid4(),
                        tenant_id=tenants[offset % len(tenants)].id,
                        provider_id=provider.id,
                        schedule_date=week_start + timedelta(days=offset),
                        facility_group=group,
                        notes="Weekly rounding assignment",
                    )
                )

        if admissions and (db.scalar(select(func.count()).select_from(AddOn)) or 0) == 0:
            for admission in admissions[:2]:
                due_at = admission.physician_visit_due_at or datetime.now(UTC) + timedelta(days=14)
                db.add(
                    AddOn(
                        id=uuid.uuid4(),
                        admission_id=admission.id,
                        tenant_id=admission.tenant_id,
                        provider_id=provider.id if provider else None,
                        due_at=due_at,
                        status="pending",
                        notes="Physician follow-up required after NP admission visit",
                    )
                )

        if (db.scalar(select(func.count()).select_from(Task)) or 0) == 0 and admissions:
            admission = admissions[0]
            db.add_all(
                [
                    Task(
                        id=uuid.uuid4(),
                        tenant_id=admission.tenant_id,
                        patient_id=admission.patient_id,
                        admission_id=admission.id,
                        assigned_to=provider.id if provider else None,
                        task_type="scheduling_request",
                        notes="Schedule John Tuesday — AKI follow up",
                        due_date=datetime.combine(
                            date.today() + timedelta(days=2),
                            time(9, 0),
                            tzinfo=UTC,
                        ),
                        status="open",
                    ),
                    Task(
                        id=uuid.uuid4(),
                        tenant_id=admission.tenant_id,
                        patient_id=admission.patient_id,
                        admission_id=admission.id,
                        task_type="provider_message",
                        notes="Please follow up BMP for Richard Thomas",
                        status="open",
                    ),
                ]
            )

        if provider and (db.scalar(select(func.count()).select_from(Notification)) or 0) == 0:
            db.add(
                Notification(
                    id=uuid.uuid4(),
                    user_id=provider.id,
                    title="72-hour visit reminder",
                    message="Richard Thomas has a 72-hour visit due soon.",
                    channel="in_app",
                )
            )
            db.add(
                UserDeviceToken(
                    id=uuid.uuid4(),
                    user_id=provider.id,
                    token="demo-web-token",
                    platform="web",
                )
            )

        if admissions and (db.scalar(select(func.count()).select_from(AuditLog)) or 0) == 0:
            first_admission = admissions[0]
            db.add(
                AuditLog(
                    id=uuid.uuid4(),
                    tenant_id=first_admission.tenant_id,
                    user_id=provider.id if provider else None,
                    entity_type="admission",
                    entity_id=str(first_admission.id),
                    action="created",
                    description="Admission created from seeded workflow data",
                )
            )

        db.commit()
        print("Config seed completed successfully")
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed_config()
