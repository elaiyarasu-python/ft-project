import uuid

from pydantic import BaseModel, ConfigDict


class DischargeResponseSchema(BaseModel):
    id: uuid.UUID
    admission_id: uuid.UUID
    admission_number: str
    patient_name: str
    tenant_id: uuid.UUID
    tenant_code: str | None
    provider_name: str | None
    planned_discharge_date: str | None
    actual_discharge_date: str | None
    disposition: str | None
    removed_from_pcc: bool
    discharge_notes: str | None

    model_config = ConfigDict(from_attributes=True, extra="forbid")
