import uuid

from fastapi import Depends
from sqlalchemy.orm import Session

from app.api.dashboard.service import DashboardService
from app.api.dashboard.schema import DashboardStatsSchema
from app.api.users.models import User
from app.config.database import get_db
from app.middleware.auth import get_current_user
from app.utils.response_schema import success_response


class DashboardController:
    def get_stats(
        self,
        tenant_id: uuid.UUID,
        db: Session = Depends(get_db),
        _: User = Depends(get_current_user),
    ) -> dict[str, object]:
        service = DashboardService(db)
        stats: DashboardStatsSchema = service.get_stats(tenant_id)
        return success_response(
            message="Dashboard stats fetched successfully",
            result=stats.model_dump(mode="json"),
        )
