
from app.api.auth.exceptions import InvalidRefreshTokenError
from app.api.auth.repository import RefreshTokenRepository
from app.api.auth.schema import LoginRequestSchema, TokenResponseSchema
from app.api.users.exceptions import UserNotFoundError
from app.api.users.models import User
from app.api.users.schema import UserCreateSchema, UserResponseSchema
from app.api.users.service import UserService
from app.config.settings import settings
from app.utils.security import (
    create_access_token,
    generate_refresh_token_value,
    get_refresh_token_expiry,
    hash_refresh_token,
)


class AuthService:
    def __init__(
        self,
        user_service: UserService,
        refresh_token_repository: RefreshTokenRepository,
    ) -> None:
        self.user_service = user_service
        self.refresh_token_repository = refresh_token_repository

    def register_user(self, payload: UserCreateSchema) -> TokenResponseSchema:
        user = self.user_service.create_user(payload)
        return self._build_token_response(user)

    def login_user(self, payload: LoginRequestSchema) -> TokenResponseSchema:
        user = self.user_service.authenticate_user(str(payload.email), payload.password)
        return self._build_token_response(user)

    def refresh_tokens(self, refresh_token: str) -> TokenResponseSchema:
        token_hash = hash_refresh_token(refresh_token)
        stored_token = self.refresh_token_repository.get_active_by_hash(token_hash)
        if stored_token is None:
            raise InvalidRefreshTokenError()

        try:
            user = self.user_service.get_user_by_id(stored_token.user_id)
        except UserNotFoundError as exc:
            raise InvalidRefreshTokenError() from exc

        if not user.is_active or user.is_deleted:
            raise InvalidRefreshTokenError()

        self.refresh_token_repository.revoke(stored_token)
        return self._build_token_response(user)

    def logout_user(self, user: User) -> None:
        self.refresh_token_repository.revoke_all_for_user(user.id)

    def _build_token_response(self, user: User) -> TokenResponseSchema:
        refresh_token_value = generate_refresh_token_value()
        self.refresh_token_repository.create(
            user_id=user.id,
            token_hash=hash_refresh_token(refresh_token_value),
            expires_at=get_refresh_token_expiry(),
        )

        return TokenResponseSchema(
            access_token=create_access_token(subject=str(user.id)),
            refresh_token=refresh_token_value,
            expires_in=settings.jwt_access_token_expire_minutes * 60,
            user=UserResponseSchema.model_validate(user),
        )
