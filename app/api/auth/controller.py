from fastapi import Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.api.auth.exceptions import InvalidRefreshTokenError
from app.api.auth.repository import RefreshTokenRepository
from app.api.auth.schema import (
    LoginRequestSchema,
    RefreshTokenRequestSchema,
    TokenResponseSchema,
)
from app.api.auth.service import AuthService
from app.api.users.exceptions import (
    EmailAlreadyRegisteredError,
    InactiveUserError,
    InvalidCredentialsError,
)
from app.api.users.models import User
from app.api.users.repository import UserRepository
from app.api.users.schema import UserCreateSchema, UserResponseSchema
from app.api.users.service import UserService
from app.config.database import get_db
from app.middleware.auth import get_current_user
from app.utils.response_schema import success_response


class AuthController:
    def register(
        self,
        request: Request,
        payload: UserCreateSchema,
        db: Session = Depends(get_db),
    ) -> dict[str, object]:
        service = self._build_service(db)
        try:
            token_response = service.register_user(payload)
        except EmailAlreadyRegisteredError as exc:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail={
                    "message": exc.message,
                    "error": {"code": "EMAIL_ALREADY_REGISTERED"},
                },
            ) from exc

        return self._token_success_response(
            message="User registered successfully",
            token_response=token_response,
        )

    def login(
        self,
        request: Request,
        payload: LoginRequestSchema,
        db: Session = Depends(get_db),
    ) -> dict[str, object]:
        service = self._build_service(db)
        try:
            token_response = service.login_user(payload)
        except (InvalidCredentialsError, InactiveUserError) as exc:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail={
                    "message": exc.message,
                    "error": {"code": "INVALID_CREDENTIALS"},
                },
                headers={"WWW-Authenticate": "Bearer"},
            ) from exc

        return self._token_success_response(
            message="Login successful",
            token_response=token_response,
        )

    def refresh(
        self,
        request: Request,
        payload: RefreshTokenRequestSchema,
        db: Session = Depends(get_db),
    ) -> dict[str, object]:
        service = self._build_service(db)
        try:
            token_response = service.refresh_tokens(payload.refresh_token)
        except InvalidRefreshTokenError as exc:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail={
                    "message": exc.message,
                    "error": {"code": "INVALID_REFRESH_TOKEN"},
                },
            ) from exc

        return self._token_success_response(
            message="Token refreshed successfully",
            token_response=token_response,
        )

    def me(
        self,
        current_user: User = Depends(get_current_user),
    ) -> dict[str, object]:
        user_data = UserResponseSchema.model_validate(current_user).model_dump(mode="json")
        return success_response(message="User fetched successfully", result=user_data)

    def logout(
        self,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db),
    ) -> dict[str, object]:
        service = self._build_service(db)
        service.logout_user(current_user)
        return success_response(message="Logout successful", result=None)

    def _build_service(self, db: Session) -> AuthService:
        user_repository = UserRepository(db)
        user_service = UserService(user_repository)
        refresh_token_repository = RefreshTokenRepository(db)
        return AuthService(user_service, refresh_token_repository)

    def _token_success_response(
        self,
        message: str,
        token_response: TokenResponseSchema,
    ) -> dict[str, object]:
        return success_response(
            message=message,
            result=token_response.model_dump(mode="json"),
        )
