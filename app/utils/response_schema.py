from typing import Any, Generic, TypeVar

from pydantic import BaseModel, ConfigDict

T = TypeVar("T")


class ApiResponse(BaseModel, Generic[T]):
    status: bool
    message: str
    result: T | None = None

    model_config = ConfigDict(extra="forbid")


class ApiErrorResponse(BaseModel):
    status: bool = False
    message: str
    error: Any | None = None

    model_config = ConfigDict(extra="forbid")


def success_response(message: str, result: Any | None = None) -> dict[str, Any]:
    return {
        "status": True,
        "message": message,
        "result": result,
    }


def error_response(message: str, error: Any | None = None) -> dict[str, Any]:
    return {
        "status": False,
        "message": message,
        "error": error,
    }

