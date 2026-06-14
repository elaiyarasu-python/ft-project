import uuid

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.api.users.models import User


class UserRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_by_id(self, user_id: uuid.UUID) -> User | None:
        statement = select(User).where(User.id == user_id, User.deleted_at.is_(None))
        return self.db.scalar(statement)

    def get_by_email(self, email: str) -> User | None:
        normalized_email = email.strip().lower()
        statement = select(User).where(
            func.lower(User.email) == normalized_email,
            User.deleted_at.is_(None),
        )
        return self.db.scalar(statement)

    def create_user(self, user: User) -> User:
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        return user

    def list_by_user_type(self, user_type: str) -> list[User]:
        statement = (
            select(User)
            .where(
                User.user_type == user_type,
                User.is_active.is_(True),
                User.deleted_at.is_(None),
            )
            .order_by(User.first_name, User.last_name)
        )
        return list(self.db.scalars(statement).all())
