import uuid

from fastapi import Depends
from sqlalchemy.orm import Session

from app.api.reports.schema import ReportsSummarySchema
from app.api.reports.service import ReportsService
from app.api.users.models import User
from app.config.database import get_db
from app.middleware.auth import get_current_user
from app.utils.response_schema import success_response


class ReportsController:
    def get_summary(
        self,
        tenant_id: uuid.UUID,
        db: Session = Depends(get_db),
        _: User = Depends(get_current_user),
    ) -> dict[str, object]:
        summary: ReportsSummarySchema = ReportsService(db).get_summary(tenant_id)
        return success_response(
            message="Reports fetched successfully",
            result=summary.model_dump(mode="json"),
        )
