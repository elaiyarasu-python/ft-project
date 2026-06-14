import uuid

from pydantic import BaseModel, ConfigDict, Field


class DropdownOptionSchema(BaseModel):
    id: uuid.UUID
    module: str
    field_key: str
    label: str
    value: str
    sort_order: int
    is_active: bool

    model_config = ConfigDict(from_attributes=True, extra="forbid")


class DropdownOptionUpdateSchema(BaseModel):
    label: str | None = None
    value: str | None = None
    sort_order: int | None = None
    is_active: bool | None = None

    model_config = ConfigDict(extra="forbid")


class DropdownOptionCreateSchema(BaseModel):
    module: str
    field_key: str
    label: str
    value: str
    sort_order: int = 0
    is_active: bool = True

    model_config = ConfigDict(extra="forbid")


class TenantModuleToggleSchema(BaseModel):
    tenant_id: uuid.UUID
    tenant_code: str
    tenant_name: str
    admissions_enabled: bool
    rta_enabled: bool
    discharge_enabled: bool
    addon_enabled: bool
    csr_enabled: bool
    scheduling_enabled: bool
    chat_enabled: bool
    reports_enabled: bool

    model_config = ConfigDict(extra="forbid")


class TenantModuleToggleUpdateSchema(BaseModel):
    admissions_enabled: bool | None = None
    rta_enabled: bool | None = None
    discharge_enabled: bool | None = None
    addon_enabled: bool | None = None
    csr_enabled: bool | None = None
    scheduling_enabled: bool | None = None
    chat_enabled: bool | None = None
    reports_enabled: bool | None = None

    model_config = ConfigDict(extra="forbid")


class NotificationSettingSchema(BaseModel):
    id: uuid.UUID
    code: str
    label: str
    hours_before: int
    channel: str
    enabled: bool

    model_config = ConfigDict(from_attributes=True, extra="forbid")


class NotificationSettingUpdateSchema(BaseModel):
    hours_before: int | None = Field(default=None, ge=0)
    channel: str | None = None
    enabled: bool | None = None

    model_config = ConfigDict(extra="forbid")


class TenantUserRoleSchema(BaseModel):
    id: uuid.UUID
    tenant_id: uuid.UUID
    tenant_code: str
    user_id: uuid.UUID
    user_name: str
    user_email: str
    role_name: str
    is_active: bool

    model_config = ConfigDict(extra="forbid")


class AuditLogSchema(BaseModel):
    id: uuid.UUID
    tenant_code: str | None
    user_name: str | None
    entity_type: str
    entity_id: str
    action: str
    description: str | None
    created_at: str

    model_config = ConfigDict(extra="forbid")
