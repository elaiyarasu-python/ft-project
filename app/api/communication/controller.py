import uuid

from fastapi import Depends
from sqlalchemy.orm import Session

from app.api.communication.schema import CommunicationItemSchema
from app.api.communication.service import CommunicationService
from app.api.users.models import User
from app.config.database import get_db
from app.middleware.auth import get_current_user
from app.utils.response_schema import success_response


class CommunicationController:
    def list_items(
        self,
        tenant_id: uuid.UUID,
        db: Session = Depends(get_db),
        _: User = Depends(get_current_user),
    ) -> dict[str, object]:
        service = CommunicationService(db)
        items: list[CommunicationItemSchema] = service.list_items(tenant_id)
        return success_response(
            message="Communication items fetched successfully",
            result=[item.model_dump(mode="json") for item in items],
        )
