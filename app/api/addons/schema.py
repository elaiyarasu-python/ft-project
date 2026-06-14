import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class AddOnResponseSchema(BaseModel):
    id: uuid.UUID
    admission_id: uuid.UUID
    admission_number: str
    patient_name: str
    tenant_id: uuid.UUID
    tenant_code: str | None
    provider_name: str | None
    due_at: datetime | None
    scheduled_at: datetime | None
    status: str
    notes: str | None
    deadline_status: str
    deadline_label: str

    model_config = ConfigDict(from_attributes=True, extra="forbid")
