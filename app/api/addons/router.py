
from fastapi import APIRouter, status

from app.api.addons.controller import AddOnController
from app.api.addons.schema import AddOnResponseSchema
from app.utils.response_schema import ApiResponse


class AddOnRouter(APIRouter):
    def __init__(self) -> None:
        super().__init__(prefix="/api/v1/add-ons", tags=["Add-Ons"])
        controller = AddOnController()

        self.add_api_route(
            "/tenant/{tenant_id}",
            controller.list_addons,
            methods=["GET"],
            response_model=ApiResponse[list[AddOnResponseSchema]],
            status_code=status.HTTP_200_OK,
            summary="List add-ons for a tenant",
        )
        self.add_api_route(
            "/{addon_id}/mark-scheduled",
            controller.mark_scheduled,
            methods=["POST"],
            response_model=ApiResponse[AddOnResponseSchema],
            status_code=status.HTTP_200_OK,
            summary="Mark add-on as scheduled",
        )
        self.add_api_route(
            "/{addon_id}/mark-complete",
            controller.mark_complete,
            methods=["POST"],
            response_model=ApiResponse[AddOnResponseSchema],
            status_code=status.HTTP_200_OK,
            summary="Mark add-on as complete",
        )
