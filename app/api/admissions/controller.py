import uuid

from fastapi import Depends, File, Form, HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.api.admissions.repository import AdmissionRepository
from app.api.admissions.schema import (
    AdmissionCreateSchema,
    AssignProviderSchema,
    DischargeCreateSchema,
    RtaCreateSchema,
    TransferAdmissionSchema,
)
from app.api.admissions.service import AdmissionService
from app.api.users.models import User
from app.config.database import get_db
from app.config.settings import settings
from app.middleware.auth import get_current_user
from app.utils.file_storage import validate_admission_notes_attachment
from app.utils.response_schema import success_response


class AdmissionController:
    def list_admissions(
        self,
        tenant_id: uuid.UUID,
        db: Session = Depends(get_db),
        _: User = Depends(get_current_user),
    ) -> dict[str, object]:
        service = AdmissionService(AdmissionRepository(db))
        admissions = service.list_admissions(tenant_id)
        return success_response(
            message="Admissions fetched successfully",
            result=[admission.model_dump(mode="json") for admission in admissions],
        )

    def create_admission(
        self,
        payload: AdmissionCreateSchema,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user),
    ) -> dict[str, object]:
        service = AdmissionService(AdmissionRepository(db))
        try:
            admission = service.create_admission(payload, current_user)
        except ValueError as exc:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail={"message": str(exc)},
            ) from exc

        return success_response(
            message="Admission created successfully",
            result=admission.model_dump(mode="json"),
        )

    def assign_provider(
        self,
        admission_id: uuid.UUID,
        payload: AssignProviderSchema,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user),
    ) -> dict[str, object]:
        service = AdmissionService(AdmissionRepository(db))
        try:
            admission = service.assign_provider(admission_id, payload, current_user)
        except LookupError as exc:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail={"message": str(exc)}) from exc
        except ValueError as exc:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail={"message": str(exc)}) from exc

        return success_response(
            message="Provider assigned successfully",
            result=admission.model_dump(mode="json"),
        )

    async def mark_notes_ready(
        self,
        admission_id: uuid.UUID,
        notes_summary: str = Form(...),
        attachment: UploadFile | None = File(None),
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user),
    ) -> dict[str, object]:
        service = AdmissionService(AdmissionRepository(db))
        attachment_filename = None
        attachment_content = None
        attachment_content_type = None

        if attachment is not None and attachment.filename:
            try:
                validate_admission_notes_attachment(attachment.filename)
            except ValueError as exc:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail={"message": str(exc)},
                ) from exc

            attachment_content = await attachment.read()
            if len(attachment_content) > settings.max_notes_attachment_bytes:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail={"message": "Attachment must be 3MB or smaller"},
                )
            attachment_filename = attachment.filename
            attachment_content_type = attachment.content_type

        try:
            admission = service.mark_notes_ready(
                admission_id,
                notes_summary=notes_summary,
                created_by=current_user,
                attachment_filename=attachment_filename,
                attachment_content=attachment_content,
                attachment_content_type=attachment_content_type,
            )
        except LookupError as exc:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail={"message": str(exc)}) from exc
        except ValueError as exc:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail={"message": str(exc)}) from exc

        return success_response(
            message="Admission marked as notes ready",
            result=admission.model_dump(mode="json"),
        )

    def list_admission_notes(
        self,
        admission_id: uuid.UUID,
        db: Session = Depends(get_db),
        _: User = Depends(get_current_user),
    ) -> dict[str, object]:
        service = AdmissionService(AdmissionRepository(db))
        try:
            notes = service.list_admission_notes(admission_id)
        except LookupError as exc:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail={"message": str(exc)}) from exc

        return success_response(
            message="Admission notes fetched successfully",
            result=[note.model_dump(mode="json") for note in notes],
        )

    def move_to_csr(
        self,
        admission_id: uuid.UUID,
        db: Session = Depends(get_db),
        _: User = Depends(get_current_user),
    ) -> dict[str, object]:
        service = AdmissionService(AdmissionRepository(db))
        try:
            admission = service.move_to_csr(admission_id)
        except LookupError as exc:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail={"message": str(exc)}) from exc
        except ValueError as exc:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail={"message": str(exc)}) from exc

        return success_response(
            message="Patient moved to CSR successfully",
            result=admission.model_dump(mode="json"),
        )

    def create_rta(
        self,
        admission_id: uuid.UUID,
        payload: RtaCreateSchema,
        db: Session = Depends(get_db),
        _: User = Depends(get_current_user),
    ) -> dict[str, object]:
        service = AdmissionService(AdmissionRepository(db))
        try:
            admission = service.create_rta(admission_id, payload)
        except LookupError as exc:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail={"message": str(exc)}) from exc

        return success_response(
            message="RTA created successfully",
            result=admission.model_dump(mode="json"),
        )

    def create_discharge(
        self,
        admission_id: uuid.UUID,
        payload: DischargeCreateSchema,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user),
    ) -> dict[str, object]:
        service = AdmissionService(AdmissionRepository(db))
        try:
            admission = service.create_discharge(admission_id, payload, current_user)
        except LookupError as exc:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail={"message": str(exc)}) from exc

        return success_response(
            message="Discharge created successfully",
            result=admission.model_dump(mode="json"),
        )

    def transfer_admission(
        self,
        admission_id: uuid.UUID,
        payload: TransferAdmissionSchema,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user),
    ) -> dict[str, object]:
        service = AdmissionService(AdmissionRepository(db))
        try:
            admission = service.transfer_admission(admission_id, payload, current_user)
        except LookupError as exc:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail={"message": str(exc)}) from exc
        except ValueError as exc:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail={"message": str(exc)}) from exc

        return success_response(
            message="Patient transferred successfully",
            result=admission.model_dump(mode="json"),
        )
