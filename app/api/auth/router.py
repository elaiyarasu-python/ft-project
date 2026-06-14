from fastapi import APIRouter, Depends, Request, status
from sqlalchemy.orm import Session

from app.api.auth.controller import AuthController
from app.api.auth.schema import LoginRequestSchema, RefreshTokenRequestSchema, TokenResponseSchema
from app.api.users.schema import UserCreateSchema, UserResponseSchema
from app.config.database import get_db
from app.middleware.rate_limit import apply_auth_rate_limit
from app.utils.response_schema import ApiResponse


class AuthRouter(APIRouter):
    def __init__(self) -> None:
        super().__init__(prefix="/api/v1/auth", tags=["Auth"])
        controller = AuthController()

        def register(
            request: Request,
            payload: UserCreateSchema,
            db: Session = Depends(get_db),
        ) -> dict[str, object]:
            return controller.register(request, payload, db)

        def login(
            request: Request,
            payload: LoginRequestSchema,
            db: Session = Depends(get_db),
        ) -> dict[str, object]:
            return controller.login(request, payload, db)

        def refresh(
            request: Request,
            payload: RefreshTokenRequestSchema,
            db: Session = Depends(get_db),
        ) -> dict[str, object]:
            return controller.refresh(request, payload, db)

        self.add_api_route(
            "/register",
            apply_auth_rate_limit(register),
            methods=["POST"],
            response_model=ApiResponse[TokenResponseSchema],
            status_code=status.HTTP_201_CREATED,
            summary="Register a user and issue a JWT",
        )
        self.add_api_route(
            "/login",
            apply_auth_rate_limit(login),
            methods=["POST"],
            response_model=ApiResponse[TokenResponseSchema],
            status_code=status.HTTP_200_OK,
            summary="Authenticate a user and issue a JWT",
        )
        self.add_api_route(
            "/refresh",
            apply_auth_rate_limit(refresh),
            methods=["POST"],
            response_model=ApiResponse[TokenResponseSchema],
            status_code=status.HTTP_200_OK,
            summary="Refresh access token using refresh token",
        )
        self.add_api_route(
            "/me",
            controller.me,
            methods=["GET"],
            response_model=ApiResponse[UserResponseSchema],
            status_code=status.HTTP_200_OK,
            summary="Get current authenticated user",
        )
        self.add_api_route(
            "/logout",
            controller.logout,
            methods=["POST"],
            response_model=ApiResponse[None],
            status_code=status.HTTP_200_OK,
            summary="Logout current user",
        )
