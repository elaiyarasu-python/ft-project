from fastapi import APIRouter, status

from app.api.admissions.controller import AdmissionController
from app.api.admissions.schema import AdmissionNoteResponseSchema, AdmissionResponseSchema
from app.utils.response_schema import ApiResponse


class AdmissionRouter(APIRouter):
    def __init__(self) -> None:
        super().__init__(prefix="/api/v1/admissions", tags=["Admissions"])
        controller = AdmissionController()

        self.add_api_route(
            "",
            controller.create_admission,
            methods=["POST"],
            response_model=ApiResponse[AdmissionResponseSchema],
            status_code=status.HTTP_201_CREATED,
            summary="Create a new admission",
        )
        self.add_api_route(
            "/tenant/{tenant_id}",
            controller.list_admissions,
            methods=["GET"],
            response_model=ApiResponse[list[AdmissionResponseSchema]],
            status_code=status.HTTP_200_OK,
            summary="List admissions for a tenant",
        )
        self.add_api_route(
            "/{admission_id}/assign-provider",
            controller.assign_provider,
            methods=["POST"],
            response_model=ApiResponse[AdmissionResponseSchema],
            status_code=status.HTTP_200_OK,
            summary="Assign provider to admission",
        )
        self.add_api_route(
            "/{admission_id}/notes-ready",
            controller.mark_notes_ready,
            methods=["POST"],
            response_model=ApiResponse[AdmissionResponseSchema],
            status_code=status.HTTP_200_OK,
            summary="Mark admission notes ready",
        )
        self.add_api_route(
            "/{admission_id}/notes",
            controller.list_admission_notes,
            methods=["GET"],
            response_model=ApiResponse[list[AdmissionNoteResponseSchema]],
            status_code=status.HTTP_200_OK,
            summary="List notes for an admission",
        )
        self.add_api_route(
            "/{admission_id}/move-to-csr",
            controller.move_to_csr,
            methods=["POST"],
            response_model=ApiResponse[AdmissionResponseSchema],
            status_code=status.HTTP_200_OK,
            summary="Confirm 72H visit and move patient to CSR",
        )
        self.add_api_route(
            "/{admission_id}/rta",
            controller.create_rta,
            methods=["POST"],
            response_model=ApiResponse[AdmissionResponseSchema],
            status_code=status.HTTP_200_OK,
            summary="Create RTA for admission",
        )
        self.add_api_route(
            "/{admission_id}/discharge",
            controller.create_discharge,
            methods=["POST"],
            response_model=ApiResponse[AdmissionResponseSchema],
            status_code=status.HTTP_200_OK,
            summary="Discharge admission",
        )
        self.add_api_route(
            "/{admission_id}/transfer",
            controller.transfer_admission,
            methods=["POST"],
            response_model=ApiResponse[AdmissionResponseSchema],
            status_code=status.HTTP_200_OK,
            summary="Transfer patient to another facility",
        )
