
from fastapi import APIRouter, status

from app.api.communication.controller import CommunicationController
from app.api.communication.schema import CommunicationItemSchema
from app.utils.response_schema import ApiResponse


class CommunicationRouter(APIRouter):
    def __init__(self) -> None:
        super().__init__(prefix="/api/v1/communication", tags=["Communication"])
        controller = CommunicationController()

        self.add_api_route(
            "/tenant/{tenant_id}",
            controller.list_items,
            methods=["GET"],
            response_model=ApiResponse[list[CommunicationItemSchema]],
            status_code=status.HTTP_200_OK,
            summary="List communication and task items",
        )
