import uuid

from fastapi import Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.tenants.repository import TenantRepository
from app.api.tenants.schema import (
    CsrPatientResponseSchema,
    CustodialIntegratedResponseSchema,
)
from app.api.tenants.service import TenantService
from app.config.database import get_db
from app.utils.response_schema import success_response


class TenantController:
    def list_tenants(self, db: Session = Depends(get_db)) -> dict[str, object]:
        service = TenantService(TenantRepository(db))
        tenants = service.list_tenants()
        return success_response(
            message="Tenants fetched successfully",
            result=[tenant.model_dump(mode="json") for tenant in tenants],
        )

    def list_csr_patients(
        self,
        tenant_id: uuid.UUID,
        db: Session = Depends(get_db),
    ) -> dict[str, object]:
        service = TenantService(TenantRepository(db))
        tenant = TenantRepository(db).get_by_id(tenant_id)
        if tenant is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail={"message": "Tenant not found"})

        patients: list[CsrPatientResponseSchema] = service.list_csr_patients(tenant_id)
        return success_response(
            message="CSR patients fetched successfully",
            result=[patient.model_dump(mode="json") for patient in patients],
        )

    def list_custodial_integrated(
        self,
        tenant_id: uuid.UUID,
        db: Session = Depends(get_db),
    ) -> dict[str, object]:
        service = TenantService(TenantRepository(db))
        tenant = TenantRepository(db).get_by_id(tenant_id)
        if tenant is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail={"message": "Tenant not found"})

        patients: list[CustodialIntegratedResponseSchema] = service.list_custodial_integrated(
            tenant_id
        )
        return success_response(
            message="Custodial integrated patients fetched successfully",
            result=[patient.model_dump(mode="json") for patient in patients],
        )
