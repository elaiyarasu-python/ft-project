
from fastapi import APIRouter, status

from app.api.rtas.controller import RtaController
from app.api.rtas.schema import RtaResponseSchema
from app.utils.response_schema import ApiResponse


class RtaRouter(APIRouter):
    def __init__(self) -> None:
        super().__init__(prefix="/api/v1/rtas", tags=["RTA"])
        controller = RtaController()

        self.add_api_route(
            "/tenant/{tenant_id}",
            controller.list_rtas,
            methods=["GET"],
            response_model=ApiResponse[list[RtaResponseSchema]],
            status_code=status.HTTP_200_OK,
            summary="List RTAs for a tenant",
        )
        self.add_api_route(
            "/{rta_id}/mark-returned",
            controller.mark_returned,
            methods=["POST"],
            response_model=ApiResponse[RtaResponseSchema],
            status_code=status.HTTP_200_OK,
            summary="Mark RTA patient as returned from hospital",
        )
