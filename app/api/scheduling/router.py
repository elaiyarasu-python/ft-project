
from fastapi import APIRouter, status

from app.api.scheduling.controller import SchedulingController
from app.api.scheduling.schema import ScheduledProviderSchema, WeeklyScheduleSchema
from app.utils.response_schema import ApiResponse


class SchedulingRouter(APIRouter):
    def __init__(self) -> None:
        super().__init__(prefix="/api/v1/scheduling", tags=["Scheduling"])
        controller = SchedulingController()

        self.add_api_route(
            "/tenant/{tenant_id}/weekly",
            controller.get_weekly_schedule,
            methods=["GET"],
            response_model=ApiResponse[WeeklyScheduleSchema],
            status_code=status.HTTP_200_OK,
            summary="Get weekly provider schedule",
        )
        self.add_api_route(
            "/tenant/{tenant_id}/providers-on-date",
            controller.get_providers_on_date,
            methods=["GET"],
            response_model=ApiResponse[list[ScheduledProviderSchema]],
            status_code=status.HTTP_200_OK,
            summary="Get providers scheduled on a specific date",
        )
