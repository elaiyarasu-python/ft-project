import uuid
from datetime import UTC, datetime

from app.api.addons.repository import AddOnRepository
from app.api.addons.schema import AddOnResponseSchema
from app.api.tenants.repository import TenantRepository


class AddOnService:
    def __init__(self, repository: AddOnRepository) -> None:
        self.repository = repository

    def list_addons(self, tenant_id: uuid.UUID) -> list[AddOnResponseSchema]:
        tenant = TenantRepository(self.repository.db).get_by_id(tenant_id)
        tenant_code = tenant.code if tenant else None
        return [
            self._to_response(addon, tenant_code)
            for addon in self.repository.list_by_tenant(tenant_id)
        ]

    def mark_scheduled(self, addon_id: uuid.UUID) -> AddOnResponseSchema:
        addon = self._get_addon_or_raise(addon_id)
        addon.status = "scheduled"
        addon.scheduled_at = datetime.now(UTC)
        self.repository.save()
        self.repository.db.refresh(addon)
        return self._to_response(addon, self._tenant_code(addon.tenant_id))

    def mark_complete(self, addon_id: uuid.UUID) -> AddOnResponseSchema:
        addon = self._get_addon_or_raise(addon_id)
        addon.status = "completed"
        self.repository.save()
        self.repository.db.refresh(addon)
        return self._to_response(addon, self._tenant_code(addon.tenant_id))

    def _get_addon_or_raise(self, addon_id: uuid.UUID):
        addon = self.repository.get_by_id(addon_id)
        if addon is None:
            raise LookupError("Add-on not found")
        return addon

    def _tenant_code(self, tenant_id: uuid.UUID) -> str | None:
        tenant = TenantRepository(self.repository.db).get_by_id(tenant_id)
        return tenant.code if tenant else None

    def _to_response(self, addon, tenant_code: str | None) -> AddOnResponseSchema:
        admission = self.repository.get_admission(addon.admission_id)
        patient = (
            self.repository.get_patient(admission.patient_id)
            if admission is not None
            else None
        )
        provider = self.repository.get_provider(addon.provider_id)
        if provider is None and admission is not None:
            provider = self.repository.get_current_provider(admission.id)

        patient_name = ""
        if patient is not None:
            patient_name = " ".join(
                part for part in [patient.first_name, patient.last_name] if part
            ).strip()

        provider_name = None
        if provider is not None:
            provider_name = " ".join(
                part for part in [provider.first_name, provider.last_name] if part
            ).strip() or provider.email

        deadline_status, deadline_label = self._deadline_status(addon)

        return AddOnResponseSchema(
            id=addon.id,
            admission_id=addon.admission_id,
            admission_number=admission.admission_number if admission else "",
            patient_name=patient_name,
            tenant_id=addon.tenant_id,
            tenant_code=tenant_code,
            provider_name=provider_name,
            due_at=addon.due_at,
            scheduled_at=addon.scheduled_at,
            status=addon.status,
            notes=addon.notes,
            deadline_status=deadline_status,
            deadline_label=deadline_label,
        )

    def _deadline_status(self, addon) -> tuple[str, str]:
        if addon.status == "completed":
            return "completed", "Completed"

        if addon.due_at is None:
            return "on_track", "No deadline"

        now = datetime.now(UTC)
        due = addon.due_at
        if due.tzinfo is None:
            due = due.replace(tzinfo=UTC)

        remaining = due - now
        if remaining.total_seconds() <= 0:
            days = max(int(abs(remaining.total_seconds()) // 86400), 1)
            return "overdue", f"Overdue {days}d"

        days_left = int(remaining.total_seconds() // 86400)
        if days_left <= 3:
            return "urgent", f"{days_left}d left"
        return "on_track", f"{days_left}d left"
