"""Typed error envelope per docs/04-architecture/api_design_standards.md.

All errors return:
    {"error": {"code", "message", "details", "request_id"}}
"""
from __future__ import annotations

from typing import Any

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException


class AppError(Exception):
    """Domain error mapped to the standard envelope."""

    def __init__(
        self,
        *,
        code: str,
        message: str,
        http_status: int = status.HTTP_400_BAD_REQUEST,
        details: dict[str, Any] | None = None,
    ) -> None:
        self.code = code
        self.message = message
        self.http_status = http_status
        self.details = details or {}
        super().__init__(message)


# Common domain errors
class InvalidCredentials(AppError):
    def __init__(self) -> None:
        super().__init__(
            code="AUTH_INVALID_CREDENTIALS",
            message="Email or password is incorrect.",
            http_status=status.HTTP_401_UNAUTHORIZED,
        )


class EmailAlreadyRegistered(AppError):
    def __init__(self) -> None:
        super().__init__(
            code="AUTH_EMAIL_TAKEN",
            message="An account with this email already exists.",
            http_status=status.HTTP_409_CONFLICT,
        )


class InvalidToken(AppError):
    def __init__(self, message: str = "Token is invalid or expired.") -> None:
        super().__init__(
            code="AUTH_INVALID_TOKEN",
            message=message,
            http_status=status.HTTP_401_UNAUTHORIZED,
        )


class PermissionDenied(AppError):
    def __init__(self) -> None:
        super().__init__(
            code="AUTH_FORBIDDEN",
            message="You do not have permission to perform this action.",
            http_status=status.HTTP_403_FORBIDDEN,
        )


def _envelope(code: str, message: str, details: dict[str, Any], request: Request) -> JSONResponse:
    request_id = getattr(request.state, "request_id", None)
    return JSONResponse(
        status_code=getattr(request.state, "_status", status.HTTP_400_BAD_REQUEST),
        content={
            "error": {
                "code": code,
                "message": message,
                "details": details,
                "request_id": request_id,
            }
        },
    )


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(AppError)
    async def _app_error(request: Request, exc: AppError) -> JSONResponse:
        request.state._status = exc.http_status
        return _envelope(exc.code, exc.message, exc.details, request)

    @app.exception_handler(RequestValidationError)
    async def _validation(request: Request, exc: RequestValidationError) -> JSONResponse:
        request.state._status = status.HTTP_422_UNPROCESSABLE_ENTITY
        return _envelope(
            "VALIDATION_ERROR",
            "Request validation failed.",
            {"errors": exc.errors()},
            request,
        )

    @app.exception_handler(StarletteHTTPException)
    async def _http(request: Request, exc: StarletteHTTPException) -> JSONResponse:
        request.state._status = exc.status_code
        return _envelope("HTTP_ERROR", str(exc.detail), {}, request)
