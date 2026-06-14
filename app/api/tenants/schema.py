import uuid
from datetime import date

from pydantic import BaseModel, ConfigDict


class TenantResponseSchema(BaseModel):
    id: uuid.UUID
    code: str
    name: str

    model_config = ConfigDict(from_attributes=True, extra="forbid")


class CsrPatientResponseSchema(BaseModel):
    id: uuid.UUID
    patient_id: uuid.UUID
    name: str
    patient_code: str
    dob: date | None
    primary_insurance: str | None
    secondary_insurance: str | None
    last_reviewed: date | None
    enrollment_status: str | None
    ccm_start_date: date | None
    last_ccm: date | None

    model_config = ConfigDict(extra="forbid")


class CustodialIntegratedResponseSchema(BaseModel):
    id: uuid.UUID
    patient_id: uuid.UUID
    name: str
    patient_code: str
    dob: date | None
    discharging_hospital: str | None
    admit_date: date | None
    comments: str | None
    pending_clinical: str | None
    skills_needed: str | None
    disposition: str | None

    model_config = ConfigDict(extra="forbid")
