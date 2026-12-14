"""Tradução dos erros do domínio para HTTP. O domínio não sabe que isto existe."""

from collections.abc import Callable

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.domain.exceptions.base import (
    BusinessRuleError,
    DomainError,
    InvalidDataError,
    NotFoundError,
)

STATUS_BY_ERROR: dict[type[DomainError], int] = {
    NotFoundError: 404,
    BusinessRuleError: 409,
    InvalidDataError: 422,
}


def register_error_handlers(app: FastAPI) -> None:
    """Registrar a categoria basta: o FastAPI aplica o mesmo tratamento às subclasses."""
    for error_type, status_code in STATUS_BY_ERROR.items():
        app.add_exception_handler(error_type, _handler_for(status_code))


def _handler_for(status_code: int) -> Callable[[Request, Exception], JSONResponse]:
    def handle(_request: Request, error: Exception) -> JSONResponse:
        return JSONResponse({"detail": str(error)}, status_code=status_code)

    return handle
