import pytest
from pydantic import ValidationError

from app.api.users.schema import UserCreateSchema


def test_user_create_schema_normalizes_blank_names() -> None:
    payload = UserCreateSchema(
        email="USER@example.com",
        password="StrongPass123",
        first_name="  Jane  ",
        last_name="   ",
    )

    assert str(payload.email) == "USER@example.com"
    assert payload.first_name == "Jane"
    assert payload.last_name is None


def test_user_create_schema_rejects_short_password() -> None:
    with pytest.raises(ValidationError):
        UserCreateSchema(email="user@example.com", password="short")


def test_user_create_schema_rejects_extra_fields() -> None:
    with pytest.raises(ValidationError):
        UserCreateSchema(
            email="user@example.com",
            password="StrongPass123",
            unknown="value",
        )

