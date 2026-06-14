import uuid
from datetime import UTC, datetime

from app.api.admissions.repository import AdmissionRepository
from app.api.rtas.repository import RtaRepository
from app.api.rtas.schema import RtaResponseSchema
from app.api.tenants.repository import TenantRepository


class RtaService:
    def __init__(self, repository: RtaRepository) -> None:
        self.repository = repository

    def list_rtas(self, tenant_id: uuid.UUID) -> list[RtaResponseSchema]:
        tenant = TenantRepository(self.repository.db).get_by_id(tenant_id)
        tenant_code = tenant.code if tenant else None
        return [
            self._to_response(rta, tenant_code)
            for rta in self.repository.list_by_tenant(tenant_id)
        ]

    def mark_returned(self, rta_id: uuid.UUID) -> RtaResponseSchema:
        rta = self.repository.get_by_id(rta_id)
        if rta is None:
            raise LookupError("RTA not found")

        rta.status = "returned"
        rta.returned_at = datetime.now(UTC)

        admission = self.repository.get_admission(rta.admission_id)
        if admission is not None:
            admission_repo = AdmissionRepository(self.repository.db)
            notes_ready_status = admission_repo.get_status_by_code("notes_ready")
            if notes_ready_status is not None:
                admission.status_id = notes_ready_status.id

        self.repository.save()
        self.repository.db.refresh(rta)

        tenant_code = None
        if admission is not None:
            tenant = TenantRepository(self.repository.db).get_by_id(admission.tenant_id)
            tenant_code = tenant.code if tenant else None

        return self._to_response(rta, tenant_code)

    def _to_response(self, rta, tenant_code: str | None) -> RtaResponseSchema:
        admission = self.repository.get_admission(rta.admission_id)
        patient = (
            self.repository.get_patient(admission.patient_id)
            if admission is not None
            else None
        )
        provider = (
            self.repository.get_current_provider(rta.admission_id)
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

        return RtaResponseSchema(
            id=rta.id,
            admission_id=rta.admission_id,
            admission_number=admission.admission_number if admission else "",
            patient_name=patient_name,
            tenant_id=admission.tenant_id if admission else uuid.UUID(int=0),
            tenant_code=tenant_code,
            provider_name=provider_name,
            rta_date=rta.rta_date.date().isoformat(),
            reason=rta.reason,
            status=rta.status,
            hospitalized_at=rta.hospitalized_at,
            returned_at=rta.returned_at,
        )
