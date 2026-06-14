import uuid
from datetime import date

from fastapi import Depends, Query
from sqlalchemy.orm import Session

from app.api.scheduling.schema import WeeklyScheduleSchema
from app.api.scheduling.service import SchedulingService
from app.api.users.models import User
from app.config.database import get_db
from app.middleware.auth import get_current_user
from app.utils.response_schema import success_response


class SchedulingController:
    def get_weekly_schedule(
        self,
        tenant_id: uuid.UUID,
        week_start: date | None = Query(default=None),
        db: Session = Depends(get_db),
        _: User = Depends(get_current_user),
    ) -> dict[str, object]:
        service = SchedulingService(db)
        schedule: WeeklyScheduleSchema = service.get_weekly_schedule(tenant_id, week_start)
        return success_response(
            message="Weekly schedule fetched successfully",
            result=schedule.model_dump(mode="json"),
        )

    def get_providers_on_date(
        self,
        tenant_id: uuid.UUID,
        schedule_date: date = Query(..., alias="schedule_date"),
        db: Session = Depends(get_db),
        _: User = Depends(get_current_user),
    ) -> dict[str, object]:
        service = SchedulingService(db)
        providers = service.get_providers_on_date(tenant_id, schedule_date)
        return success_response(
            message="Scheduled providers fetched successfully",
            result=[provider.model_dump(mode="json") for provider in providers],
        )
