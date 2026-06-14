import uuid
from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, Field


class AdmissionCreateSchema(BaseModel):
    first_name: str = Field(min_length=1, max_length=100)
    last_name: str = Field(min_length=1, max_length=100)
    dob: date
    tenant_id: uuid.UUID
    admission_date: date
    admission_time: str = "09:00"
    discharging_hospital: str = Field(min_length=1, max_length=255)

    model_config = ConfigDict(extra="forbid")


class AdmissionResponseSchema(BaseModel):
    id: uuid.UUID
    admission_number: str
    first_name: str
    last_name: str
    dob: date | None
    tenant_id: uuid.UUID
    tenant_code: str | None = None
    discharging_hospital: str | None
    provider_name: str | None = None
    admit_date: str
    status: str
    status_label: str
    seventy_two_hour_status: str
    seventy_two_hour_label: str

    model_config = ConfigDict(extra="forbid")


class NotesReadySchema(BaseModel):
    notes_summary: str = Field(min_length=1)

    model_config = ConfigDict(extra="forbid")


class AdmissionNoteResponseSchema(BaseModel):
    id: uuid.UUID
    admission_id: uuid.UUID
    tenant_id: uuid.UUID
    note_type: str
    summary: str
    attachment_file_name: str | None = None
    attachment_content_type: str | None = None
    created_by: uuid.UUID | None = None
    created_by_name: str | None = None
    created_at: datetime

    model_config = ConfigDict(extra="forbid")


class AssignProviderSchema(BaseModel):
    provider_id: uuid.UUID
    assign_as_nurse_practitioner: bool = False

    model_config = ConfigDict(extra="forbid")


class RtaCreateSchema(BaseModel):
    reason: str = Field(min_length=1)
    rta_date: date

    model_config = ConfigDict(extra="forbid")


class DischargeCreateSchema(BaseModel):
    discharge_date: date
    disposition: str = Field(min_length=1, max_length=100)

    model_config = ConfigDict(extra="forbid")


class TransferAdmissionSchema(BaseModel):
    target_tenant_id: uuid.UUID
    transfer_date: date

    model_config = ConfigDict(extra="forbid")
