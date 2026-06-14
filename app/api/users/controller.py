from fastapi import Depends
from sqlalchemy.orm import Session

from app.api.users.models import User
from app.api.users.repository import UserRepository
from app.api.users.schema import UserResponseSchema
from app.config.database import get_db
from app.middleware.auth import get_current_user
from app.utils.response_schema import success_response


class UserController:
    def get_me(
        self,
        current_user: User = Depends(get_current_user),
    ) -> dict[str, object]:
        user_data = UserResponseSchema.model_validate(current_user).model_dump(mode="json")
        return success_response(message="User fetched successfully", result=user_data)

    def list_providers(
        self,
        db: Session = Depends(get_db),
        _: User = Depends(get_current_user),
    ) -> dict[str, object]:
        providers = UserRepository(db).list_by_user_type("provider")
        return success_response(
            message="Providers fetched successfully",
            result=[
                UserResponseSchema.model_validate(provider).model_dump(mode="json")
                for provider in providers
            ],
        )

    def list_nurse_practitioners(
        self,
        db: Session = Depends(get_db),
        _: User = Depends(get_current_user),
    ) -> dict[str, object]:
        nurse_practitioners = UserRepository(db).list_by_user_type("nurse_practitioner")
        return success_response(
            message="Nurse practitioners fetched successfully",
            result=[
                UserResponseSchema.model_validate(nurse_practitioner).model_dump(mode="json")
                for nurse_practitioner in nurse_practitioners
            ],
        )

