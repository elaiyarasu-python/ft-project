
from fastapi import APIRouter, status

from app.api.config.controller import ConfigController
from app.api.config.schema import (
    AuditLogSchema,
    DropdownOptionSchema,
    NotificationSettingSchema,
    TenantModuleToggleSchema,
    TenantUserRoleSchema,
)
from app.utils.response_schema import ApiResponse


class ConfigRouter(APIRouter):
    def __init__(self) -> None:
        super().__init__(prefix="/api/v1/config", tags=["Configuration"])
        controller = ConfigController()

        self.add_api_route(
            "/dropdown-options",
            controller.list_dropdown_options,
            methods=["GET"],
            response_model=ApiResponse[list[DropdownOptionSchema]],
            status_code=status.HTTP_200_OK,
        )
        self.add_api_route(
            "/dropdown-options",
            controller.create_dropdown_option,
            methods=["POST"],
            response_model=ApiResponse[DropdownOptionSchema],
            status_code=status.HTTP_201_CREATED,
        )
        self.add_api_route(
            "/dropdown-options/{option_id}",
            controller.update_dropdown_option,
            methods=["PATCH"],
            response_model=ApiResponse[DropdownOptionSchema],
            status_code=status.HTTP_200_OK,
        )
        self.add_api_route(
            "/location-toggles",
            controller.list_tenant_toggles,
            methods=["GET"],
            response_model=ApiResponse[list[TenantModuleToggleSchema]],
            status_code=status.HTTP_200_OK,
        )
        self.add_api_route(
            "/location-toggles/{tenant_id}",
            controller.update_tenant_toggle,
            methods=["PATCH"],
            response_model=ApiResponse[TenantModuleToggleSchema],
            status_code=status.HTTP_200_OK,
        )
        self.add_api_route(
            "/notifications",
            controller.list_notifications,
            methods=["GET"],
            response_model=ApiResponse[list[NotificationSettingSchema]],
            status_code=status.HTTP_200_OK,
        )
        self.add_api_route(
            "/notifications/{setting_id}",
            controller.update_notification,
            methods=["PATCH"],
            response_model=ApiResponse[NotificationSettingSchema],
            status_code=status.HTTP_200_OK,
        )
        self.add_api_route(
            "/tenant-user-roles",
            controller.list_tenant_user_roles,
            methods=["GET"],
            response_model=ApiResponse[list[TenantUserRoleSchema]],
            status_code=status.HTTP_200_OK,
        )
        self.add_api_route(
            "/audit-logs",
            controller.list_audit_logs,
            methods=["GET"],
            response_model=ApiResponse[list[AuditLogSchema]],
            status_code=status.HTTP_200_OK,
        )
