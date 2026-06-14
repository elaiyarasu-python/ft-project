import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class CommunicationItemSchema(BaseModel):
    id: uuid.UUID
    task_type: str
    category: str
    patient_name: str | None
    message: str
    assigned_to_name: str | None
    status: str
    due_date: datetime | None
    created_at: datetime

    model_config = ConfigDict(extra="forbid")
