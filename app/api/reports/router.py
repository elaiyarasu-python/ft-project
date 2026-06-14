from fastapi import APIRouter, status

from app.api.reports.controller import ReportsController
from app.api.reports.schema import ReportsSummarySchema
from app.utils.response_schema import ApiResponse


class ReportsRouter(APIRouter):
    def __init__(self) -> None:
        super().__init__(prefix="/api/v1/reports", tags=["Reports"])
        controller = ReportsController()

        self.add_api_route(
            "/tenant/{tenant_id}",
            controller.get_summary,
            methods=["GET"],
            response_model=ApiResponse[ReportsSummarySchema],
            status_code=status.HTTP_200_OK,
            summary="Get basic reports summary for a tenant",
        )
