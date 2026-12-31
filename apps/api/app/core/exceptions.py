"""StaticFlowAI Centralized Exception Handling"""

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from starlette import status
import logging

from app.core.logging import get_logger

logger = get_logger(__name__)


class StaticFlowAIError(Exception):
    """Base exception for StaticFlowAI application."""

    def __init__(
        self,
        code: str,
        message: str,
        status_code: int = status.HTTP_500_INTERNAL_SERVER_ERROR,
        details: dict | None = None,
    ):
        self.code = code
        self.message = message
        self.status_code = status_code
        self.details = details or {}
        logger.error(
            f"StaticFlowAI error [{code}]: {message}",
            extra={"code": code, "status_code": status_code, "details": self.details},
        )


class ValidationError(StaticFlowAIError):
    """Validation error exception."""

    def __init__(self, message: str, details: dict | None = None):
        super().__init__(
            code="VALIDATION_ERROR",
            message=message,
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            details=details,
        )


class NotFoundError(StaticFlowAIError):
    """Resource not found exception."""

    def __init__(self, resource: str, identifier: str | None = None):
        super().__init__(
            code="NOT_FOUND",
            message=f"{resource} not found",
            status_code=status.HTTP_404_NOT_FOUND,
            details={"resource": resource, "identifier": identifier} if identifier else {"resource": resource},
        )


class AuthorizationError(StaticFlowAIError):
    """Authorization exception."""

    def __init__(self, message: str = "Not authorized"):
        super().__init__(
            code="AUTHORIZATION_ERROR",
            message=message,
            status_code=status.HTTP_403_FORBIDDEN,
        )


class ConflictError(StaticFlowAIError):
    """Resource conflict exception."""

    def __init__(self, message: str):
        super().__init__(
            code="CONFLICT_ERROR",
            message=message,
            status_code=status.HTTP_409_CONFLICT,
        )


def register_exception_handlers(app: FastAPI) -> None:
    """Register global exception handlers for the FastAPI application."""

    @app.exception_handler(StaticFlowAIError)
    async def static_flowai_error_handler(request: Request, exc: StaticFlowAIError):
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "error": {
                    "code": exc.code,
                    "message": exc.message,
                    "details": exc.details if exc.details else None,
                }
            },
        )

    @app.exception_handler(404)
    async def not_found_handler(request: Request, exc):
        return JSONResponse(
            status_code=404,
            content={"error": {"code": "NOT_FOUND", "message": "Resource not found"}},
        )

    @app.exception_handler(405)
    async def method_not_found_handler(request: Request, exc):
        return JSONResponse(
            status_code=405,
            content={"error": {"code": "METHOD_NOT_ALLOWED", "message": "Method not allowed"}},
        )