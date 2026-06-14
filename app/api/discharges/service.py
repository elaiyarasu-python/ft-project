import uuid

from app.api.discharges.repository import DischargeRepository
from app.api.discharges.schema import DischargeResponseSchema
from app.api.tenants.repository import TenantRepository


class DischargeService:
    def __init__(self, repository: DischargeRepository) -> None:
        self.repository = repository

    def list_discharges(self, tenant_id: uuid.UUID) -> list[DischargeResponseSchema]:
        tenant = TenantRepository(self.repository.db).get_by_id(tenant_id)
        tenant_code = tenant.code if tenant else None
        return [
            self._to_response(discharge, tenant_code)
            for discharge in self.repository.list_by_tenant(tenant_id)
        ]

    def mark_pcc_removed(self, discharge_id: uuid.UUID) -> DischargeResponseSchema:
        discharge = self.repository.get_by_id(discharge_id)
        if discharge is None:
            raise LookupError("Discharge not found")

        discharge.removed_from_pcc = True
        self.repository.save()
        self.repository.db.refresh(discharge)

        admission = self.repository.get_admission(discharge.admission_id)
        tenant_code = None
        if admission is not None:
            tenant = TenantRepository(self.repository.db).get_by_id(admission.tenant_id)
            tenant_code = tenant.code if tenant else None

        return self._to_response(discharge, tenant_code)

    def _to_response(self, discharge, tenant_code: str | None) -> DischargeResponseSchema:
        admission = self.repository.get_admission(discharge.admission_id)
        patient = (
            self.repository.get_patient(admission.patient_id)
            if admission is not None
            else None
        )
        provider = (
            self.repository.get_current_provider(discharge.admission_id)
            if admission is not None
            else None
        )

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

        return DischargeResponseSchema(
            id=discharge.id,
            admission_id=discharge.admission_id,
            admission_number=admission.admission_number if admission else "",
            patient_name=patient_name,
            tenant_id=admission.tenant_id if admission else uuid.UUID(int=0),
            tenant_code=tenant_code,
            provider_name=provider_name,
            planned_discharge_date=(
                discharge.planned_discharge_date.isoformat()
                if discharge.planned_discharge_date
                else None
            ),
            actual_discharge_date=(
                discharge.actual_discharge_date.isoformat()
                if discharge.actual_discharge_date
                else None
            ),
            disposition=discharge.disposition,
            removed_from_pcc=discharge.removed_from_pcc,
            discharge_notes=discharge.discharge_notes,
        )
