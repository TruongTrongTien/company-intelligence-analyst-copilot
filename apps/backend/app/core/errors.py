from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from fastapi import HTTPException


@dataclass(slots=True)
class ApiError:
    code: str
    message: str
    status_code: int = 400
    details: dict[str, Any] | None = None

    def to_http_exception(self) -> HTTPException:
        payload: dict[str, Any] = {
            "code": self.code,
            "message": self.message,
        }
        if self.details:
            payload["details"] = self.details
        return HTTPException(status_code=self.status_code, detail=payload)


class ServiceError(Exception):
    def __init__(
        self,
        code: str,
        message: str,
        *,
        status_code: int = 400,
        details: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(message)
        self.error = ApiError(
            code=code,
            message=message,
            status_code=status_code,
            details=details,
        )


def service_error_to_http(error: ServiceError) -> HTTPException:
    return error.error.to_http_exception()
