
from fastapi import APIRouter, status

from app.api.discharges.controller import DischargeController
from app.api.discharges.schema import DischargeResponseSchema
from app.utils.response_schema import ApiResponse


class DischargeRouter(APIRouter):
    def __init__(self) -> None:
        super().__init__(prefix="/api/v1/discharges", tags=["Discharges"])
        controller = DischargeController()

        self.add_api_route(
            "/tenant/{tenant_id}",
            controller.list_discharges,
            methods=["GET"],
            response_model=ApiResponse[list[DischargeResponseSchema]],
            status_code=status.HTTP_200_OK,
            summary="List discharges for a tenant",
        )
        self.add_api_route(
            "/{discharge_id}/mark-pcc-removed",
            controller.mark_pcc_removed,
            methods=["POST"],
            response_model=ApiResponse[DischargeResponseSchema],
            status_code=status.HTTP_200_OK,
            summary="Mark discharge as removed from PCC",
        )
