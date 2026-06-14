from app.api.users.exceptions import (
    EmailAlreadyRegisteredError,
    InactiveUserError,
    InvalidCredentialsError,
    UserNotFoundError,
)
from app.api.users.models import User
from app.api.users.repository import UserRepository
from app.api.users.schema import UserCreateSchema
from app.utils.security import hash_password, verify_password


class UserService:
    def __init__(self, repository: UserRepository) -> None:
        self.repository = repository

    def create_user(self, payload: UserCreateSchema) -> User:
        email = str(payload.email).strip().lower()
        if self.repository.get_by_email(email) is not None:
            raise EmailAlreadyRegisteredError

        user = User(
            email=email,
            password_hash=hash_password(payload.password),
            first_name=payload.first_name,
            last_name=payload.last_name,
            user_type="admin",
        )
        return self.repository.create_user(user)

    def authenticate_user(self, email: str, password: str) -> User:
        user = self.repository.get_by_email(email)
        if user is None or not verify_password(password, user.password_hash):
            raise InvalidCredentialsError

        if not user.is_active:
            raise InactiveUserError

        if user.is_deleted:
            raise UserNotFoundError

        return user

    def get_user_by_id(self, user_id) -> User:
        user = self.repository.get_by_id(user_id)
        if user is None:
            raise UserNotFoundError
        return user

