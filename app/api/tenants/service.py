import uuid

from app.api.tenants.repository import TenantRepository
from app.api.tenants.schema import (
    CsrPatientResponseSchema,
    CustodialIntegratedResponseSchema,
    TenantResponseSchema,
)


class TenantService:
    def __init__(self, repository: TenantRepository) -> None:
        self.repository = repository

    def list_tenants(self) -> list[TenantResponseSchema]:
        return [
            TenantResponseSchema.model_validate(tenant)
            for tenant in self.repository.list_active()
        ]

    def list_csr_patients(self, tenant_id: uuid.UUID) -> list[CsrPatientResponseSchema]:
        rows = self.repository.list_csr_patients(tenant_id)
        return [
            CsrPatientResponseSchema(
                id=custodial.id,
                patient_id=patient.id,
                name=f"{patient.first_name} {patient.last_name}",
                patient_code=patient.mrn or f"P-{str(patient.id)[:8]}",
                dob=patient.dob,
                primary_insurance=custodial.primary_insurance,
                secondary_insurance=custodial.secondary_insurance,
                last_reviewed=custodial.date_reviewed,
                enrollment_status=custodial.enrollment_status,
                ccm_start_date=custodial.ccm_start_date,
                last_ccm=custodial.last_ccm,
            )
            for custodial, patient in rows
        ]

    def list_custodial_integrated(
        self,
        tenant_id: uuid.UUID,
    ) -> list[CustodialIntegratedResponseSchema]:
        rows = self.repository.list_custodial_integrated(tenant_id)
        return [
            CustodialIntegratedResponseSchema(
                id=census.id,
                patient_id=patient.id,
                name=f"{patient.first_name} {patient.last_name}",
                patient_code=patient.mrn or f"P-{str(patient.id)[:8]}",
                dob=patient.dob,
                discharging_hospital=admission.discharging_hospital,
                admit_date=admission.admission_date.date() if admission.admission_date else None,
                comments=census.comments,
                pending_clinical=census.pending_clinical,
                skills_needed=census.skills_needed,
                disposition=census.disposition,
            )
            for census, patient, admission in rows
        ]
