from fastapi import APIRouter, status

from app.api.tenants.controller import TenantController
from app.api.tenants.schema import (
    CsrPatientResponseSchema,
    CustodialIntegratedResponseSchema,
    TenantResponseSchema,
)
from app.utils.response_schema import ApiResponse


class TenantRouter(APIRouter):
    def __init__(self) -> None:
        super().__init__(prefix="/api/v1/tenants", tags=["Tenants"])
        controller = TenantController()

        self.add_api_route(
            "",
            controller.list_tenants,
            methods=["GET"],
            response_model=ApiResponse[list[TenantResponseSchema]],
            status_code=status.HTTP_200_OK,
            summary="List SNF facilities (tenants)",
        )
        self.add_api_route(
            "/{tenant_id}/csr-patients",
            controller.list_csr_patients,
            methods=["GET"],
            response_model=ApiResponse[list[CsrPatientResponseSchema]],
            status_code=status.HTTP_200_OK,
            summary="List CSR workspace patients for a tenant",
        )
        self.add_api_route(
            "/{tenant_id}/custodial-integrated",
            controller.list_custodial_integrated,
            methods=["GET"],
            response_model=ApiResponse[list[CustodialIntegratedResponseSchema]],
            status_code=status.HTTP_200_OK,
            summary="List custodial integrated patients for a tenant",
        )
