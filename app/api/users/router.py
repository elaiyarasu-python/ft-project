from fastapi import APIRouter, status

from app.api.users.controller import UserController
from app.api.users.schema import UserResponseSchema
from app.utils.response_schema import ApiResponse


class UserRouter(APIRouter):
    def __init__(self) -> None:
        super().__init__(prefix="/api/v1/users", tags=["Users"])
        controller = UserController()

        self.add_api_route(
            "/me",
            controller.get_me,
            methods=["GET"],
            response_model=ApiResponse[UserResponseSchema],
            status_code=status.HTTP_200_OK,
            summary="Get current user profile",
        )
        self.add_api_route(
            "/providers",
            controller.list_providers,
            methods=["GET"],
            response_model=ApiResponse[list[UserResponseSchema]],
            status_code=status.HTTP_200_OK,
            summary="List provider users",
        )
        self.add_api_route(
            "/nurse-practitioners",
            controller.list_nurse_practitioners,
            methods=["GET"],
            response_model=ApiResponse[list[UserResponseSchema]],
            status_code=status.HTTP_200_OK,
            summary="List nurse practitioner users",
        )

