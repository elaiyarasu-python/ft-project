import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.admissions.models import Task
from app.api.communication.schema import CommunicationItemSchema
from app.api.patients.models import Patient
from app.api.users.models import User


class CommunicationService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def list_items(self, tenant_id: uuid.UUID) -> list[CommunicationItemSchema]:
        statement = (
            select(Task)
            .where(Task.tenant_id == tenant_id)
            .order_by(Task.created_at.desc())
        )
        tasks = list(self.db.scalars(statement).all())
        return [self._to_item(task) for task in tasks]

    def _to_item(self, task: Task) -> CommunicationItemSchema:
        patient_name = None
        if task.patient_id is not None:
            patient = self.db.get(Patient, task.patient_id)
            if patient is not None:
                patient_name = " ".join(
                    part for part in [patient.first_name, patient.last_name] if part
                ).strip()

        assigned_name = None
        if task.assigned_to is not None:
            user = self.db.get(User, task.assigned_to)
            if user is not None:
                assigned_name = " ".join(
                    part for part in [user.first_name, user.last_name] if part
                ).strip() or user.email

        category = "scribe_request"
        if task.task_type in {"provider_message", "provider_chat"}:
            category = "provider_chat"

        return CommunicationItemSchema(
            id=task.id,
            task_type=task.task_type,
            category=category,
            patient_name=patient_name,
            message=task.notes or task.task_type.replace("_", " ").title(),
            assigned_to_name=assigned_name,
            status=task.status,
            due_date=task.due_date,
            created_at=task.created_at,
        )
