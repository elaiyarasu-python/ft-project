import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.config.models import AuditLog, DropdownOption, NotificationSetting, TenantModuleToggle
from app.api.rbac.models import Role, TenantUser
from app.api.tenants.models import Tenant
from app.api.users.models import User


class ConfigRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def list_dropdown_options(self) -> list[DropdownOption]:
        statement = select(DropdownOption).order_by(
            DropdownOption.module,
            DropdownOption.field_key,
            DropdownOption.sort_order,
        )
        return list(self.db.scalars(statement).all())

    def get_dropdown_option(self, option_id: uuid.UUID) -> DropdownOption | None:
        return self.db.get(DropdownOption, option_id)

    def list_tenant_toggles(self) -> list[TenantModuleToggle]:
        return list(self.db.scalars(select(TenantModuleToggle)).all())

    def get_tenant_toggle(self, tenant_id: uuid.UUID) -> TenantModuleToggle | None:
        return self.db.get(TenantModuleToggle, tenant_id)

    def list_notifications(self) -> list[NotificationSetting]:
        statement = select(NotificationSetting).order_by(NotificationSetting.code)
        return list(self.db.scalars(statement).all())

    def get_notification(self, setting_id: uuid.UUID) -> NotificationSetting | None:
        return self.db.get(NotificationSetting, setting_id)

    def list_tenants(self) -> list[Tenant]:
        statement = select(Tenant).order_by(Tenant.code)
        return list(self.db.scalars(statement).all())

    def list_tenant_users(self) -> list[TenantUser]:
        statement = select(TenantUser).order_by(TenantUser.created_at.desc())
        return list(self.db.scalars(statement).all())

    def list_audit_logs(self) -> list[AuditLog]:
        statement = select(AuditLog).order_by(AuditLog.created_at.desc()).limit(100)
        return list(self.db.scalars(statement).all())

    def get_tenant(self, tenant_id: uuid.UUID) -> Tenant | None:
        return self.db.get(Tenant, tenant_id)

    def get_user(self, user_id: uuid.UUID) -> User | None:
        return self.db.get(User, user_id)

    def get_role(self, role_id: uuid.UUID) -> Role | None:
        return self.db.get(Role, role_id)

    def save(self) -> None:
        self.db.commit()

    def add(self, entity) -> None:
        self.db.add(entity)
