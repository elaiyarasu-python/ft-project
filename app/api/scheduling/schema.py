import uuid
from datetime import date

from pydantic import BaseModel, ConfigDict


class ScheduleEntrySchema(BaseModel):
    id: uuid.UUID
    tenant_id: uuid.UUID
    tenant_code: str | None
    provider_id: uuid.UUID
    provider_name: str
    schedule_date: date
    facility_group: str
    notes: str | None

    model_config = ConfigDict(from_attributes=True, extra="forbid")


class ScheduledProviderSchema(BaseModel):
    id: uuid.UUID
    name: str
    email: str

    model_config = ConfigDict(extra="forbid")


class WeeklyScheduleSchema(BaseModel):
    week_start: date
    week_end: date
    providers: list[str]
    days: list[str]
    cells: dict[str, dict[str, list[ScheduleEntrySchema]]]

    model_config = ConfigDict(extra="forbid")
