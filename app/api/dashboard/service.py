import uuid
from datetime import UTC, date, datetime, timedelta

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.api.admissions.models import AddOn, Admission, Discharge, Rta, Task, WorkflowStatus
from app.api.dashboard.schema import DashboardAlertSchema, DashboardStatsSchema
from app.api.patients.models import Patient


class DashboardService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_stats(self, tenant_id: uuid.UUID) -> DashboardStatsSchema:
        today = date.today()
        now = datetime.now(UTC)

        admissions = self._tenant_admissions(tenant_id)
        new_today = sum(1 for admission in admissions if admission.admission_date.date() == today)

        pending_72h = 0
        alerts: list[DashboardAlertSchema] = []

        for admission in admissions:
            status = self._admission_status_code(admission.status_id)
            if status in {"completed", "transferred"}:
                continue
            if admission.first_visit_due_at is None:
                continue

            due = admission.first_visit_due_at
            if due.tzinfo is None:
                due = due.replace(tzinfo=UTC)

            if due > now:
                hours_left = int((due - now).total_seconds() // 3600)
                if hours_left <= 24:
                    pending_72h += 1
                    patient_name = self._patient_name(admission.patient_id)
                    if hours_left <= 4:
                        alerts.append(
                            DashboardAlertSchema(
                                patient_name=patient_name,
                                message=f"{hours_left}h left for 72H visit",
                                severity="warning",
                                href="/admissions",
                            )
                        )
            else:
                pending_72h += 1
                hours_over = max(int((now - due).total_seconds() // 3600), 1)
                alerts.append(
                    DashboardAlertSchema(
                        patient_name=self._patient_name(admission.patient_id),
                        message=f"72H visit overdue by {hours_over}h",
                        severity="danger",
                        href="/admissions",
                    )
                )

        active_rtas = self.db.scalar(
            select(func.count())
            .select_from(Rta)
            .join(Admission, Rta.admission_id == Admission.id)
            .where(Admission.tenant_id == tenant_id, Rta.status == "hospitalized")
        ) or 0

        upcoming_discharges = self.db.scalar(
            select(func.count())
            .select_from(Discharge)
            .join(Admission, Discharge.admission_id == Admission.id)
            .where(
                Admission.tenant_id == tenant_id,
                Discharge.planned_discharge_date.is_not(None),
                Discharge.planned_discharge_date >= today,
                Discharge.planned_discharge_date <= today + timedelta(days=7),
            )
        ) or 0

        pending_addons = self.db.scalar(
            select(func.count())
            .select_from(AddOn)
            .where(
                AddOn.tenant_id == tenant_id,
                AddOn.status.in_(["pending", "scheduled"]),
            )
        ) or 0

        open_tasks = self.db.scalar(
            select(func.count())
            .select_from(Task)
            .where(Task.tenant_id == tenant_id, Task.status == "open")
        ) or 0

        return DashboardStatsSchema(
            new_admissions_today=new_today,
            pending_72h_visits=pending_72h,
            pending_30d_addons=pending_addons,
            active_rtas=active_rtas,
            upcoming_discharges=upcoming_discharges,
            open_tasks=open_tasks,
            alerts=alerts[:5],
        )

    def _tenant_admissions(self, tenant_id: uuid.UUID) -> list[Admission]:
        statement = select(Admission).where(
            Admission.tenant_id == tenant_id,
            Admission.deleted_at.is_(None),
        )
        return list(self.db.scalars(statement).all())

    def _admission_status_code(self, status_id: uuid.UUID | None) -> str | None:
        if status_id is None:
            return None
        status = self.db.get(WorkflowStatus, status_id)
        return status.code if status else None

    def _patient_name(self, patient_id: uuid.UUID) -> str:
        patient = self.db.get(Patient, patient_id)
        if patient is None:
            return "Unknown"
        return " ".join(part for part in [patient.first_name, patient.last_name] if part).strip()
