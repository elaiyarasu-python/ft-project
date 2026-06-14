import uuid

from fastapi import Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.config.repository import ConfigRepository
from app.api.config.schema import (
    AuditLogSchema,
    DropdownOptionCreateSchema,
    DropdownOptionUpdateSchema,
    NotificationSettingUpdateSchema,
    TenantModuleToggleUpdateSchema,
    TenantUserRoleSchema,
)
from app.api.config.service import ConfigService
from app.api.users.models import User
from app.config.database import get_db
from app.middleware.auth import get_current_user
from app.utils.response_schema import success_response


class ConfigController:
    def list_dropdown_options(
        self,
        db: Session = Depends(get_db),
        _: User = Depends(get_current_user),
    ) -> dict[str, object]:
        service = ConfigService(ConfigRepository(db))
        options = service.list_dropdown_options()
        return success_response(
            message="Dropdown options fetched successfully",
            result=[option.model_dump(mode="json") for option in options],
        )

    def create_dropdown_option(
        self,
        payload: DropdownOptionCreateSchema,
        db: Session = Depends(get_db),
        _: User = Depends(get_current_user),
    ) -> dict[str, object]:
        service = ConfigService(ConfigRepository(db))
        option = service.create_dropdown_option(payload)
        return success_response(
            message="Dropdown option created successfully",
            result=option.model_dump(mode="json"),
        )

    def update_dropdown_option(
        self,
        option_id: uuid.UUID,
        payload: DropdownOptionUpdateSchema,
        db: Session = Depends(get_db),
        _: User = Depends(get_current_user),
    ) -> dict[str, object]:
        service = ConfigService(ConfigRepository(db))
        try:
            option = service.update_dropdown_option(option_id, payload)
        except LookupError as exc:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail={"message": str(exc)}) from exc
        return success_response(
            message="Dropdown option updated successfully",
            result=option.model_dump(mode="json"),
        )

    def list_tenant_toggles(
        self,
        db: Session = Depends(get_db),
        _: User = Depends(get_current_user),
    ) -> dict[str, object]:
        service = ConfigService(ConfigRepository(db))
        toggles = service.list_tenant_toggles()
        return success_response(
            message="Location toggles fetched successfully",
            result=[toggle.model_dump(mode="json") for toggle in toggles],
        )

    def update_tenant_toggle(
        self,
        tenant_id: uuid.UUID,
        payload: TenantModuleToggleUpdateSchema,
        db: Session = Depends(get_db),
        _: User = Depends(get_current_user),
    ) -> dict[str, object]:
        service = ConfigService(ConfigRepository(db))
        try:
            toggle = service.update_tenant_toggle(tenant_id, payload)
        except LookupError as exc:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail={"message": str(exc)}) from exc
        return success_response(
            message="Location toggle updated successfully",
            result=toggle.model_dump(mode="json"),
        )

    def list_notifications(
        self,
        db: Session = Depends(get_db),
        _: User = Depends(get_current_user),
    ) -> dict[str, object]:
        service = ConfigService(ConfigRepository(db))
        settings = service.list_notifications()
        return success_response(
            message="Notification settings fetched successfully",
            result=[setting.model_dump(mode="json") for setting in settings],
        )

    def update_notification(
        self,
        setting_id: uuid.UUID,
        payload: NotificationSettingUpdateSchema,
        db: Session = Depends(get_db),
        _: User = Depends(get_current_user),
    ) -> dict[str, object]:
        service = ConfigService(ConfigRepository(db))
        try:
            setting = service.update_notification(setting_id, payload)
        except LookupError as exc:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail={"message": str(exc)}) from exc
        return success_response(
            message="Notification setting updated successfully",
            result=setting.model_dump(mode="json"),
        )

    def list_tenant_user_roles(
        self,
        db: Session = Depends(get_db),
        _: User = Depends(get_current_user),
    ) -> dict[str, object]:
        service = ConfigService(ConfigRepository(db))
        roles: list[TenantUserRoleSchema] = service.list_tenant_user_roles()
        return success_response(
            message="Tenant user roles fetched successfully",
            result=[role.model_dump(mode="json") for role in roles],
        )

    def list_audit_logs(
        self,
        db: Session = Depends(get_db),
        _: User = Depends(get_current_user),
    ) -> dict[str, object]:
        service = ConfigService(ConfigRepository(db))
        logs: list[AuditLogSchema] = service.list_audit_logs()
        return success_response(
            message="Audit logs fetched successfully",
            result=[log.model_dump(mode="json") for log in logs],
        )
