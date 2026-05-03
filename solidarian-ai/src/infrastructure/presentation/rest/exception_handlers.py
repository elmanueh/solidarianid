import logging
from collections.abc import Awaitable, Callable
from typing import Any, cast

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.exc import SQLAlchemyError
from starlette.exceptions import HTTPException as StarletteHTTPException
from starlette.responses import Response

from src.domain.exception.errors import (
    DomainError,
    EntityNotFoundError,
    SummarizationError,
    ValidationError as DomainValidationError,
)

logger = logging.getLogger(__name__)

HttpExceptionHandler = Callable[[Request, Exception], Response | Awaitable[Response]]


def _payload(detail: Any) -> dict[str, Any]:
    return {"detail": detail}


async def entity_not_found_exception_handler(
    _: Request,
    exc: EntityNotFoundError,
) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_404_NOT_FOUND,
        content=_payload(str(exc)),
    )


async def domain_validation_exception_handler(
    _: Request,
    exc: DomainValidationError,
) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content=_payload(str(exc)),
    )


async def domain_exception_handler(_: Request, exc: DomainError) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content=_payload(str(exc)),
    )


async def summarization_exception_handler(
    _: Request,
    exc: SummarizationError,
) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        content=_payload(str(exc)),
    )


async def request_validation_exception_handler(
    _: Request,
    exc: RequestValidationError,
) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content=_payload(exc.errors()),
    )


async def http_exception_handler(
    _: Request,
    exc: StarletteHTTPException,
) -> JSONResponse:
    return JSONResponse(
        status_code=exc.status_code,
        content=_payload(exc.detail),
    )


async def not_implemented_exception_handler(
    _: Request,
    exc: NotImplementedError,
) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        content=_payload(str(exc) or "Operation not implemented"),
    )


async def value_error_exception_handler(
    _: Request,
    exc: ValueError,
) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content=_payload(str(exc) or "Unexpected value error"),
    )


async def type_error_exception_handler(
    _: Request,
    exc: TypeError,
) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content=_payload(str(exc) or "Unexpected type error"),
    )


async def runtime_error_exception_handler(
    _: Request,
    exc: RuntimeError,
) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        content=_payload(str(exc) or "Runtime service is unavailable"),
    )


async def os_error_exception_handler(_: Request, exc: OSError) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        content=_payload(str(exc) or "Required resource is unavailable"),
    )


async def connection_error_exception_handler(
    _: Request,
    exc: ConnectionError,
) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        content=_payload(str(exc) or "External service connection failed"),
    )


async def sqlalchemy_exception_handler(
    _: Request,
    exc: SQLAlchemyError,
) -> JSONResponse:
    logger.exception("Database error", exc_info=exc)
    return JSONResponse(
        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        content=_payload("Database service is temporarily unavailable"),
    )


async def unhandled_exception_handler(_: Request, exc: Exception) -> JSONResponse:
    logger.exception("Unhandled exception", exc_info=exc)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content=_payload("Internal server error"),
    )


def _as_http_exception_handler(handler: object) -> HttpExceptionHandler:
    return cast(HttpExceptionHandler, handler)


def register_exception_handlers(app: FastAPI) -> None:
    app.add_exception_handler(
        EntityNotFoundError,
        _as_http_exception_handler(entity_not_found_exception_handler),
    )
    app.add_exception_handler(
        DomainValidationError,
        _as_http_exception_handler(domain_validation_exception_handler),
    )
    app.add_exception_handler(
        DomainError,
        _as_http_exception_handler(domain_exception_handler),
    )
    app.add_exception_handler(
        SummarizationError,
        _as_http_exception_handler(summarization_exception_handler),
    )
    app.add_exception_handler(
        RequestValidationError,
        _as_http_exception_handler(request_validation_exception_handler),
    )
    app.add_exception_handler(
        StarletteHTTPException,
        _as_http_exception_handler(http_exception_handler),
    )
    app.add_exception_handler(
        NotImplementedError,
        _as_http_exception_handler(not_implemented_exception_handler),
    )
    app.add_exception_handler(
        ValueError,
        _as_http_exception_handler(value_error_exception_handler),
    )
    app.add_exception_handler(
        TypeError,
        _as_http_exception_handler(type_error_exception_handler),
    )
    app.add_exception_handler(
        RuntimeError,
        _as_http_exception_handler(runtime_error_exception_handler),
    )
    app.add_exception_handler(
        OSError,
        _as_http_exception_handler(os_error_exception_handler),
    )
    app.add_exception_handler(
        ConnectionError,
        _as_http_exception_handler(connection_error_exception_handler),
    )
    app.add_exception_handler(
        SQLAlchemyError,
        _as_http_exception_handler(sqlalchemy_exception_handler),
    )
    app.add_exception_handler(
        Exception,
        _as_http_exception_handler(unhandled_exception_handler),
    )
