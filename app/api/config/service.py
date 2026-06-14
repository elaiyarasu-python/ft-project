import uuid

from app.api.config.models import DropdownOption, TenantModuleToggle
from app.api.config.repository import ConfigRepository
from app.api.config.schema import (
    AuditLogSchema,
    DropdownOptionCreateSchema,
    DropdownOptionSchema,
    DropdownOptionUpdateSchema,
    NotificationSettingSchema,
    NotificationSettingUpdateSchema,
    TenantModuleToggleSchema,
    TenantModuleToggleUpdateSchema,
    TenantUserRoleSchema,
)


class ConfigService:
    def __init__(self, repository: ConfigRepository) -> None:
        self.repository = repository

    def list_dropdown_options(self) -> list[DropdownOptionSchema]:
        return [
            DropdownOptionSchema.model_validate(option)
            for option in self.repository.list_dropdown_options()
        ]

    def create_dropdown_option(
        self,
        payload: DropdownOptionCreateSchema,
    ) -> DropdownOptionSchema:
        option = DropdownOption(**payload.model_dump())
        self.repository.add(option)
        self.repository.save()
        self.repository.db.refresh(option)
        return DropdownOptionSchema.model_validate(option)

    def update_dropdown_option(
        self,
        option_id: uuid.UUID,
        payload: DropdownOptionUpdateSchema,
    ) -> DropdownOptionSchema:
        option = self.repository.get_dropdown_option(option_id)
        if option is None:
            raise LookupError("Dropdown option not found")

        for key, value in payload.model_dump(exclude_unset=True).items():
            setattr(option, key, value)

        self.repository.save()
        self.repository.db.refresh(option)
        return DropdownOptionSchema.model_validate(option)

    def list_tenant_toggles(self) -> list[TenantModuleToggleSchema]:
        toggles = {toggle.tenant_id: toggle for toggle in self.repository.list_tenant_toggles()}

        results: list[TenantModuleToggleSchema] = []
        for tenant in self.repository.list_tenants():
            tenant_id = tenant.id
            toggle = toggles.get(tenant_id)
            if toggle is None:
                toggle = TenantModuleToggle(tenant_id=tenant_id)
                self.repository.add(toggle)
                self.repository.save()
                self.repository.db.refresh(toggle)

            results.append(
                TenantModuleToggleSchema(
                    tenant_id=tenant.id,
                    tenant_code=tenant.code,
                    tenant_name=tenant.name,
                    admissions_enabled=toggle.admissions_enabled,
                    rta_enabled=toggle.rta_enabled,
                    discharge_enabled=toggle.discharge_enabled,
                    addon_enabled=toggle.addon_enabled,
                    csr_enabled=toggle.csr_enabled,
                    scheduling_enabled=toggle.scheduling_enabled,
                    chat_enabled=toggle.chat_enabled,
                    reports_enabled=toggle.reports_enabled,
                )
            )

        return sorted(results, key=lambda item: item.tenant_code)

    def update_tenant_toggle(
        self,
        tenant_id: uuid.UUID,
        payload: TenantModuleToggleUpdateSchema,
    ) -> TenantModuleToggleSchema:
        tenant = self.repository.get_tenant(tenant_id)
        if tenant is None:
            raise LookupError("Tenant not found")

        toggle = self.repository.get_tenant_toggle(tenant_id)
        if toggle is None:
            toggle = TenantModuleToggle(tenant_id=tenant_id)
            self.repository.add(toggle)

        for key, value in payload.model_dump(exclude_unset=True).items():
            setattr(toggle, key, value)

        self.repository.save()
        self.repository.db.refresh(toggle)

        return TenantModuleToggleSchema(
            tenant_id=tenant.id,
            tenant_code=tenant.code,
            tenant_name=tenant.name,
            admissions_enabled=toggle.admissions_enabled,
            rta_enabled=toggle.rta_enabled,
            discharge_enabled=toggle.discharge_enabled,
            addon_enabled=toggle.addon_enabled,
            csr_enabled=toggle.csr_enabled,
            scheduling_enabled=toggle.scheduling_enabled,
            chat_enabled=toggle.chat_enabled,
            reports_enabled=toggle.reports_enabled,
        )

    def list_notifications(self) -> list[NotificationSettingSchema]:
        return [
            NotificationSettingSchema.model_validate(setting)
            for setting in self.repository.list_notifications()
        ]

    def update_notification(
        self,
        setting_id: uuid.UUID,
        payload: NotificationSettingUpdateSchema,
    ) -> NotificationSettingSchema:
        setting = self.repository.get_notification(setting_id)
        if setting is None:
            raise LookupError("Notification setting not found")

        for key, value in payload.model_dump(exclude_unset=True).items():
            setattr(setting, key, value)

        self.repository.save()
        self.repository.db.refresh(setting)
        return NotificationSettingSchema.model_validate(setting)

    def list_tenant_user_roles(self) -> list[TenantUserRoleSchema]:
        results: list[TenantUserRoleSchema] = []
        for tenant_user in self.repository.list_tenant_users():
            tenant = self.repository.get_tenant(tenant_user.tenant_id)
            user = self.repository.get_user(tenant_user.user_id)
            role = self.repository.get_role(tenant_user.role_id)
            if tenant is None or user is None or role is None:
                continue

            user_name = " ".join(
                part for part in [user.first_name, user.last_name] if part
            ).strip() or user.email

            results.append(
                TenantUserRoleSchema(
                    id=tenant_user.id,
                    tenant_id=tenant.id,
                    tenant_code=tenant.code,
                    user_id=user.id,
                    user_name=user_name,
                    user_email=user.email,
                    role_name=role.name,
                    is_active=tenant_user.is_active,
                )
            )

        return results

    def list_audit_logs(self) -> list[AuditLogSchema]:
        results: list[AuditLogSchema] = []
        for log in self.repository.list_audit_logs():
            tenant = self.repository.get_tenant(log.tenant_id) if log.tenant_id else None
            user = self.repository.get_user(log.user_id) if log.user_id else None
            user_name = None
            if user is not None:
                user_name = " ".join(
                    part for part in [user.first_name, user.last_name] if part
                ).strip() or user.email

            results.append(
                AuditLogSchema(
                    id=log.id,
                    tenant_code=tenant.code if tenant else None,
                    user_name=user_name,
                    entity_type=log.entity_type,
                    entity_id=log.entity_id,
                    action=log.action,
                    description=log.description,
                    created_at=log.created_at.isoformat(),
                )
            )

        return results
