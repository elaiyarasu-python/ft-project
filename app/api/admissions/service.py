import uuid
from datetime import UTC, datetime, time, timedelta

from sqlalchemy import select

from app.api.admissions.models import (
    AddOn,
    Admission,
    AdmissionNote,
    CustodialPatient,
    Discharge,
    PatientCensus,
    ProviderAssignment,
    Rta,
)
from app.api.admissions.repository import AdmissionRepository
from app.api.admissions.schema import (
    AdmissionCreateSchema,
    AdmissionResponseSchema,
    AdmissionNoteResponseSchema,
    AssignProviderSchema,
    DischargeCreateSchema,
    RtaCreateSchema,
    TransferAdmissionSchema,
)
from app.config.settings import settings
from app.utils.file_storage import save_admission_notes_attachment
from app.api.patients.models import Patient
from app.api.tenants.repository import TenantRepository
from app.api.users.models import User


class AdmissionService:
    def __init__(self, repository: AdmissionRepository) -> None:
        self.repository = repository

    def list_admissions(self, tenant_id: uuid.UUID) -> list[AdmissionResponseSchema]:
        admissions = self.repository.list_by_tenant(tenant_id)
        tenant = TenantRepository(self.repository.db).get_by_id(tenant_id)
        tenant_code = tenant.code if tenant else None
        return [
            self._to_response(admission, tenant_code)
            for admission in admissions
        ]

    def create_admission(
        self,
        payload: AdmissionCreateSchema,
        created_by: User,
    ) -> AdmissionResponseSchema:
        patient = Patient(
            first_name=payload.first_name.strip(),
            last_name=payload.last_name.strip(),
            dob=payload.dob,
        )
        self.repository.create_patient(patient)

        admission_dt = self.repository.combine_admission_datetime(
            payload.admission_date,
            payload.admission_time,
        )
        new_status = self.repository.get_status_by_code("new")
        if new_status is None:
            raise ValueError("Default admission status not configured")

        admission = Admission(
            admission_number=self.repository.get_next_admission_number(),
            tenant_id=payload.tenant_id,
            patient_id=patient.id,
            admission_date=admission_dt,
            discharging_hospital=payload.discharging_hospital,
            status_id=new_status.id,
            first_visit_due_at=admission_dt + timedelta(hours=72),
            physician_visit_due_at=admission_dt + timedelta(days=30),
            created_by=created_by.id,
        )
        created = self.repository.create_admission(admission)
        tenant = TenantRepository(self.repository.db).get_by_id(payload.tenant_id)
        return self._to_response(created, tenant.code if tenant else None)

    def assign_provider(
        self,
        admission_id: uuid.UUID,
        payload: AssignProviderSchema,
        assigned_by: User,
    ) -> AdmissionResponseSchema:
        admission = self._get_admission_or_raise(admission_id)
        current_status = self.repository.get_status(admission.status_id)
        if current_status is None or current_status.code != "new":
            raise ValueError("Admission must be in New status")

        assigned_status = self.repository.get_status_by_code("provider_assigned")
        if assigned_status is None:
            raise ValueError("Provider assigned status not configured")

        assignee = self.repository.db.get(User, payload.provider_id)
        if assignee is None:
            raise ValueError("Selected assignee not found")

        expected_user_type = (
            "nurse_practitioner" if payload.assign_as_nurse_practitioner else "provider"
        )
        if assignee.user_type != expected_user_type:
            raise ValueError(
                "Selected user does not match the requested assignment type",
            )

        if not payload.assign_as_nurse_practitioner:
            self._ensure_provider_scheduled_on_admission_date(admission, assignee.id)

        self.repository.create_provider_assignment(
            ProviderAssignment(
                admission_id=admission.id,
                provider_id=payload.provider_id,
                assigned_by=assigned_by.id,
                is_current=True,
            )
        )
        admission.status_id = assigned_status.id

        if payload.assign_as_nurse_practitioner:
            due_at = admission.physician_visit_due_at
            if due_at is None:
                admission_dt = admission.admission_date
                if admission_dt.tzinfo is None:
                    admission_dt = admission_dt.replace(tzinfo=UTC)
                due_at = admission_dt + timedelta(days=30)

            self.repository.db.add(
                AddOn(
                    admission_id=admission.id,
                    tenant_id=admission.tenant_id,
                    provider_id=None,
                    due_at=due_at,
                    status="pending",
                    notes=(
                        "30-day physician add-on auto-created after nurse practitioner assignment"
                    ),
                )
            )

        self.repository.save()
        self.repository.db.refresh(admission)
        tenant = TenantRepository(self.repository.db).get_by_id(admission.tenant_id)
        return self._to_response(admission, tenant.code if tenant else None)

    def _ensure_provider_scheduled_on_admission_date(
        self,
        admission: Admission,
        provider_id: uuid.UUID,
    ) -> None:
        from app.api.config.models import ScheduleEntry

        schedule_date = admission.admission_date.date()
        statement = (
            select(ScheduleEntry)
            .where(
                ScheduleEntry.tenant_id == admission.tenant_id,
                ScheduleEntry.provider_id == provider_id,
                ScheduleEntry.schedule_date == schedule_date,
                ScheduleEntry.facility_group != "Off",
            )
            .limit(1)
        )
        if self.repository.db.scalar(statement) is None:
            raise ValueError(
                "Selected provider is not scheduled for this admission date",
            )

    def mark_notes_ready(
        self,
        admission_id: uuid.UUID,
        notes_summary: str,
        created_by: User,
        attachment_filename: str | None = None,
        attachment_content: bytes | None = None,
        attachment_content_type: str | None = None,
    ) -> AdmissionResponseSchema:
        admission = self._get_admission_or_raise(admission_id)
        current_status = self.repository.get_status(admission.status_id)
        if current_status is None or current_status.code != "provider_assigned":
            raise ValueError("Admission must be in Provider Assigned status")

        notes_status = self.repository.get_status_by_code("notes_ready")
        if notes_status is None:
            raise ValueError("Notes ready status not configured")

        normalized_summary = notes_summary.strip()
        if not normalized_summary:
            raise ValueError("Notes summary is required")

        stored_name = None
        if attachment_content is not None and attachment_filename:
            if len(attachment_content) > settings.max_notes_attachment_bytes:
                raise ValueError("Attachment must be 3MB or smaller")

            stored_name = save_admission_notes_attachment(
                admission.id,
                attachment_filename,
                attachment_content,
            )

        self.repository.create_admission_note(
            AdmissionNote(
                admission_id=admission.id,
                tenant_id=admission.tenant_id,
                note_type="notes_ready",
                summary=normalized_summary,
                attachment_file_name=attachment_filename,
                attachment_stored_name=stored_name,
                attachment_content_type=attachment_content_type,
                created_by=created_by.id,
            )
        )

        admission.notes_ready = True
        admission.status_id = notes_status.id

        self.repository.save()
        self.repository.db.refresh(admission)
        tenant = TenantRepository(self.repository.db).get_by_id(admission.tenant_id)
        return self._to_response(admission, tenant.code if tenant else None)

    def list_admission_notes(
        self,
        admission_id: uuid.UUID,
    ) -> list[AdmissionNoteResponseSchema]:
        admission = self._get_admission_or_raise(admission_id)
        notes = self.repository.list_admission_notes(admission.id)

        responses: list[AdmissionNoteResponseSchema] = []
        for note in notes:
            author = (
                self.repository.get_user(note.created_by)
                if note.created_by is not None
                else None
            )
            author_name = None
            if author is not None:
                author_name = " ".join(
                    part for part in [author.first_name, author.last_name] if part
                ).strip() or author.email

            responses.append(
                AdmissionNoteResponseSchema(
                    id=note.id,
                    admission_id=note.admission_id,
                    tenant_id=note.tenant_id,
                    note_type=note.note_type,
                    summary=note.summary,
                    attachment_file_name=note.attachment_file_name,
                    attachment_content_type=note.attachment_content_type,
                    created_by=note.created_by,
                    created_by_name=author_name,
                    created_at=note.created_at,
                )
            )

        return responses

    def move_to_csr(self, admission_id: uuid.UUID) -> AdmissionResponseSchema:
        admission = self._get_admission_or_raise(admission_id)
        current_status = self.repository.get_status(admission.status_id)
        if current_status is None or current_status.code != "notes_ready":
            raise ValueError("Admission must be in Notes Ready status before moving to CSR")

        completed_status = self.repository.get_status_by_code("completed")
        if completed_status is None:
            raise ValueError("Completed status not configured")

        self._ensure_csr_census_record(admission)
        self._ensure_csr_workspace_patient(admission)
        admission.status_id = completed_status.id

        self.repository.save()
        self.repository.db.refresh(admission)
        tenant = TenantRepository(self.repository.db).get_by_id(admission.tenant_id)
        return self._to_response(admission, tenant.code if tenant else None)

    def create_rta(
        self,
        admission_id: uuid.UUID,
        payload: RtaCreateSchema,
    ) -> AdmissionResponseSchema:
        admission = self._get_admission_or_raise(admission_id)
        self.repository.deactivate_active_census(admission.id, "rta")
        rta_dt = datetime.combine(payload.rta_date, time(12, 0), tzinfo=UTC)
        self.repository.create_rta(
            Rta(
                admission_id=admission.id,
                rta_date=rta_dt,
                reason=payload.reason,
                status="hospitalized",
                hospitalized_at=datetime.now(UTC),
            )
        )
        transferred_status = self.repository.get_status_by_code("transferred")
        if transferred_status:
            admission.status_id = transferred_status.id
            self.repository.save()
            self.repository.db.refresh(admission)
        tenant = TenantRepository(self.repository.db).get_by_id(admission.tenant_id)
        return self._to_response(admission, tenant.code if tenant else None)

    def create_discharge(
        self,
        admission_id: uuid.UUID,
        payload: DischargeCreateSchema,
        created_by: User,
    ) -> AdmissionResponseSchema:
        admission = self._get_admission_or_raise(admission_id)
        self.repository.deactivate_active_census(admission.id, "discharged")
        self.repository.create_discharge(
            Discharge(
                admission_id=admission.id,
                planned_discharge_date=payload.discharge_date,
                actual_discharge_date=payload.discharge_date,
                disposition=payload.disposition,
                created_by=created_by.id,
            )
        )
        completed_status = self.repository.get_status_by_code("completed")
        if completed_status:
            admission.status_id = completed_status.id
            self.repository.save()
            self.repository.db.refresh(admission)
        tenant = TenantRepository(self.repository.db).get_by_id(admission.tenant_id)
        return self._to_response(admission, tenant.code if tenant else None)

    def transfer_admission(
        self,
        admission_id: uuid.UUID,
        payload: TransferAdmissionSchema,
        created_by: User,
    ) -> AdmissionResponseSchema:
        admission = self._get_admission_or_raise(admission_id)
        if admission.tenant_id == payload.target_tenant_id:
            raise ValueError("Target facility must be different from current facility")

        transferred_status = self.repository.get_status_by_code("transferred")
        assigned_status = self.repository.get_status_by_code("provider_assigned")
        if transferred_status is None:
            raise ValueError("Transferred status not configured")

        transfer_dt = datetime.combine(payload.transfer_date, time(12, 0), tzinfo=UTC)
        current_provider = self.repository.get_current_provider(admission.id)
        current_census = self.repository.deactivate_active_census(
            admission.id,
            "transferred",
        )

        admission.status_id = transferred_status.id

        new_admission = Admission(
            admission_number=self.repository.get_next_admission_number(),
            tenant_id=payload.target_tenant_id,
            patient_id=admission.patient_id,
            admission_date=transfer_dt,
            discharging_hospital=admission.discharging_hospital,
            status_id=assigned_status.id if assigned_status and current_provider else transferred_status.id,
            first_visit_due_at=transfer_dt + timedelta(hours=72),
            physician_visit_due_at=transfer_dt + timedelta(days=30),
            created_by=created_by.id,
        )
        self.repository.db.add(new_admission)
        self.repository.flush()

        if current_provider is not None:
            self.repository.create_provider_assignment(
                ProviderAssignment(
                    admission_id=new_admission.id,
                    provider_id=current_provider.id,
                    assigned_by=created_by.id,
                    is_current=True,
                )
            )

        if current_census is not None:
            self.repository.create_patient_census(
                PatientCensus(
                    tenant_id=payload.target_tenant_id,
                    patient_id=admission.patient_id,
                    admission_id=new_admission.id,
                    active_provider_id=current_provider.id if current_provider else None,
                    current_status="active",
                    comments=current_census.comments,
                    pending_clinical=current_census.pending_clinical,
                    skills_needed=current_census.skills_needed,
                    disposition=current_census.disposition,
                    is_active=True,
                )
            )

        self.repository.save()
        self.repository.db.refresh(new_admission)
        tenant = TenantRepository(self.repository.db).get_by_id(new_admission.tenant_id)
        return self._to_response(new_admission, tenant.code if tenant else None)

    def _get_admission_or_raise(self, admission_id: uuid.UUID) -> Admission:
        admission = self.repository.get_by_id(admission_id)
        if admission is None:
            raise LookupError("Admission not found")
        return admission

    def _ensure_csr_census_record(self, admission: Admission) -> PatientCensus:
        existing = self.repository.get_active_census_by_admission(admission.id)
        if existing is not None:
            return existing

        current_provider = self.repository.get_current_provider(admission.id)
        notes_summary = self.repository.get_latest_note_summary(admission.id, "notes_ready")

        return self.repository.create_patient_census(
            PatientCensus(
                tenant_id=admission.tenant_id,
                patient_id=admission.patient_id,
                admission_id=admission.id,
                active_provider_id=current_provider.id if current_provider else None,
                current_status="active",
                comments=notes_summary,
                is_active=True,
                entered_at=datetime.now(UTC),
            )
        )

    def _ensure_csr_workspace_patient(self, admission: Admission) -> CustodialPatient | None:
        existing = self.repository.get_active_custodial_patient(
            admission.tenant_id,
            admission.patient_id,
        )
        if existing is not None:
            return existing

        return self.repository.create_custodial_patient(
            CustodialPatient(
                tenant_id=admission.tenant_id,
                patient_id=admission.patient_id,
                enrollment_status="pending",
                is_active=True,
            )
        )

    def _to_response(
        self,
        admission: Admission,
        tenant_code: str | None,
    ) -> AdmissionResponseSchema:
        patient = self.repository.get_patient(admission.patient_id)
        provider = self.repository.get_current_provider(admission.id)
        status = self.repository.get_status(admission.status_id)
        seventy_two = self._compute_seventy_two_hour(admission)

        provider_name = None
        if provider:
            provider_name = " ".join(
                part for part in [provider.first_name, provider.last_name] if part
            ).strip() or provider.email

        return AdmissionResponseSchema(
            id=admission.id,
            admission_number=admission.admission_number,
            first_name=patient.first_name if patient else "",
            last_name=patient.last_name if patient else "",
            dob=patient.dob if patient else None,
            tenant_id=admission.tenant_id,
            tenant_code=tenant_code,
            discharging_hospital=admission.discharging_hospital,
            provider_name=provider_name,
            admit_date=admission.admission_date.date().isoformat(),
            status=status.code if status else "new",
            status_label=status.label if status else "New",
            seventy_two_hour_status=seventy_two[0],
            seventy_two_hour_label=seventy_two[1],
        )

    def _compute_seventy_two_hour(self, admission: Admission) -> tuple[str, str]:
        status = self.repository.get_status(admission.status_id)
        if status and status.code in {"completed", "transferred"}:
            label = "Transferred" if status.code == "transferred" else "Completed"
            return status.code if status.code == "transferred" else "completed", label

        if admission.first_visit_due_at is None:
            return "completed", "Completed"

        now = datetime.now(UTC)
        due = admission.first_visit_due_at
        if due.tzinfo is None:
            due = due.replace(tzinfo=UTC)

        remaining = due - now
        if remaining.total_seconds() <= 0:
            hours = int(abs(remaining.total_seconds()) // 3600) or 1
            return "overdue", f"Overdue {hours}h"

        hours_left = int(remaining.total_seconds() // 3600)
        if hours_left <= 4:
            return "urgent", f"{hours_left}h left"
        return "on_track", f"{hours_left}h left"
