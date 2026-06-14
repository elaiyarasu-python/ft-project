import uuid

from fastapi import Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.discharges.repository import DischargeRepository
from app.api.discharges.schema import DischargeResponseSchema
from app.api.discharges.service import DischargeService
from app.api.users.models import User
from app.config.database import get_db
from app.middleware.auth import get_current_user
from app.utils.response_schema import success_response


class DischargeController:
    def list_discharges(
        self,
        tenant_id: uuid.UUID,
        db: Session = Depends(get_db),
        _: User = Depends(get_current_user),
    ) -> dict[str, object]:
        service = DischargeService(DischargeRepository(db))
        discharges: list[DischargeResponseSchema] = service.list_discharges(tenant_id)
        return success_response(
            message="Discharges fetched successfully",
            result=[discharge.model_dump(mode="json") for discharge in discharges],
        )

    def mark_pcc_removed(
        self,
        discharge_id: uuid.UUID,
        db: Session = Depends(get_db),
        _: User = Depends(get_current_user),
    ) -> dict[str, object]:
        service = DischargeService(DischargeRepository(db))
        try:
            discharge = service.mark_pcc_removed(discharge_id)
        except LookupError as exc:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={"message": str(exc)},
            ) from exc

        return success_response(
            message="Discharge marked as removed from PCC",
            result=discharge.model_dump(mode="json"),
        )
