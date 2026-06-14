import uuid
from datetime import UTC

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.api.admissions.models import AddOn, Admission, Discharge, Rta
from app.api.patients.models import Patient
from app.api.reports.schema import (
    ReportActivitySchema,
    ReportMetricSchema,
    ReportsSummarySchema,
)


class ReportsService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_summary(self, tenant_id: uuid.UUID) -> ReportsSummarySchema:
        admissions_count = self.db.scalar(
            select(func.count()).select_from(Admission).where(Admission.tenant_id == tenant_id)
        ) or 0
        discharges_count = self.db.scalar(
            select(func.count())
            .select_from(Discharge)
            .join(Admission, Discharge.admission_id == Admission.id)
            .where(Admission.tenant_id == tenant_id)
        ) or 0
        active_rtas = self.db.scalar(
            select(func.count())
            .select_from(Rta)
            .join(Admission, Rta.admission_id == Admission.id)
            .where(Admission.tenant_id == tenant_id, Rta.status == "hospitalized")
        ) or 0
        open_addons = self.db.scalar(
            select(func.count())
            .select_from(AddOn)
            .where(AddOn.tenant_id == tenant_id, AddOn.status.in_(["pending", "scheduled"]))
        ) or 0

        metrics = [
            ReportMetricSchema(label="Admissions", value=admissions_count),
            ReportMetricSchema(label="Discharges", value=discharges_count),
            ReportMetricSchema(label="Active RTAs", value=active_rtas),
            ReportMetricSchema(label="Open Add-ons", value=open_addons),
        ]

        recent_activity: list[ReportActivitySchema] = []
        admissions = list(
            self.db.scalars(
                select(Admission)
                .where(Admission.tenant_id == tenant_id)
                .order_by(Admission.created_at.desc())
                .limit(5)
            ).all()
        )
        for admission in admissions:
            patient = self.db.get(Patient, admission.patient_id)
            recent_activity.append(
                ReportActivitySchema(
                    patient_name=(
                        " ".join(part for part in [patient.first_name, patient.last_name] if part).strip()
                        if patient
                        else "Unknown"
                    ),
                    module="Admission",
                    status="Created",
                    date=admission.created_at.astimezone(UTC).date().isoformat()
                    if admission.created_at.tzinfo
                    else admission.created_at.date().isoformat(),
                )
            )

        return ReportsSummarySchema(metrics=metrics, recent_activity=recent_activity)
