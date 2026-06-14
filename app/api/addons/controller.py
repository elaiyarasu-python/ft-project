import uuid

from fastapi import Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.addons.repository import AddOnRepository
from app.api.addons.service import AddOnService
from app.api.users.models import User
from app.config.database import get_db
from app.middleware.auth import get_current_user
from app.utils.response_schema import success_response


class AddOnController:
    def list_addons(
        self,
        tenant_id: uuid.UUID,
        db: Session = Depends(get_db),
        _: User = Depends(get_current_user),
    ) -> dict[str, object]:
        service = AddOnService(AddOnRepository(db))
        addons = service.list_addons(tenant_id)
        return success_response(
            message="Add-ons fetched successfully",
            result=[addon.model_dump(mode="json") for addon in addons],
        )

    def mark_scheduled(
        self,
        addon_id: uuid.UUID,
        db: Session = Depends(get_db),
        _: User = Depends(get_current_user),
    ) -> dict[str, object]:
        service = AddOnService(AddOnRepository(db))
        try:
            addon = service.mark_scheduled(addon_id)
        except LookupError as exc:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail={"message": str(exc)}) from exc
        return success_response(
            message="Add-on marked as scheduled",
            result=addon.model_dump(mode="json"),
        )

    def mark_complete(
        self,
        addon_id: uuid.UUID,
        db: Session = Depends(get_db),
        _: User = Depends(get_current_user),
    ) -> dict[str, object]:
        service = AddOnService(AddOnRepository(db))
        try:
            addon = service.mark_complete(addon_id)
        except LookupError as exc:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail={"message": str(exc)}) from exc
        return success_response(
            message="Add-on marked as complete",
            result=addon.model_dump(mode="json"),
        )
