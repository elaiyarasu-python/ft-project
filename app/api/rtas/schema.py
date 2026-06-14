import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class RtaResponseSchema(BaseModel):
    id: uuid.UUID
    admission_id: uuid.UUID
    admission_number: str
    patient_name: str
    tenant_id: uuid.UUID
    tenant_code: str | None
    provider_name: str | None
    rta_date: str
    reason: str | None
    status: str
    hospitalized_at: datetime | None
    returned_at: datetime | None

    model_config = ConfigDict(from_attributes=True, extra="forbid")
