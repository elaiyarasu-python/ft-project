
from fastapi import APIRouter, status

from app.api.dashboard.controller import DashboardController
from app.api.dashboard.schema import DashboardStatsSchema
from app.utils.response_schema import ApiResponse


class DashboardRouter(APIRouter):
    def __init__(self) -> None:
        super().__init__(prefix="/api/v1/dashboard", tags=["Dashboard"])
        controller = DashboardController()

        self.add_api_route(
            "/tenant/{tenant_id}",
            controller.get_stats,
            methods=["GET"],
            response_model=ApiResponse[DashboardStatsSchema],
            status_code=status.HTTP_200_OK,
            summary="Get dashboard stats for a tenant",
        )
