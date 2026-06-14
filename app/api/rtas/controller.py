import uuid

from fastapi import Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.rtas.repository import RtaRepository
from app.api.rtas.schema import RtaResponseSchema
from app.api.rtas.service import RtaService
from app.api.users.models import User
from app.config.database import get_db
from app.middleware.auth import get_current_user
from app.utils.response_schema import success_response


class RtaController:
    def list_rtas(
        self,
        tenant_id: uuid.UUID,
        db: Session = Depends(get_db),
        _: User = Depends(get_current_user),
    ) -> dict[str, object]:
        service = RtaService(RtaRepository(db))
        rtas: list[RtaResponseSchema] = service.list_rtas(tenant_id)
        return success_response(
            message="RTAs fetched successfully",
            result=[rta.model_dump(mode="json") for rta in rtas],
        )

    def mark_returned(
        self,
        rta_id: uuid.UUID,
        db: Session = Depends(get_db),
        _: User = Depends(get_current_user),
    ) -> dict[str, object]:
        service = RtaService(RtaRepository(db))
        try:
            rta = service.mark_returned(rta_id)
        except LookupError as exc:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={"message": str(exc)},
            ) from exc

        return success_response(
            message="Patient marked as returned",
            result=rta.model_dump(mode="json"),
        )
