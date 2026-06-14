import pytest
from sqlalchemy.orm import Session

from app.api.users.exceptions import EmailAlreadyRegisteredError
from app.api.users.repository import UserRepository
from app.api.users.schema import UserCreateSchema
from app.api.users.service import UserService


def test_create_user_hashes_password_and_authenticates(db_session: Session) -> None:
    service = UserService(UserRepository(db_session))
    payload = UserCreateSchema(email="USER@example.com", password="StrongPass123")

    user = service.create_user(payload)

    assert user.id is not None
    assert user.email == "user@example.com"
    assert user.password_hash != "StrongPass123"
    assert service.authenticate_user("user@example.com", "StrongPass123").id == user.id


def test_create_user_rejects_duplicate_email(db_session: Session) -> None:
    service = UserService(UserRepository(db_session))
    payload = UserCreateSchema(email="user@example.com", password="StrongPass123")

    service.create_user(payload)

    with pytest.raises(EmailAlreadyRegisteredError):
        service.create_user(payload)

