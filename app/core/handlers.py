from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.core.exceptions import (
    BusinessRuleError,
    InvalidStatusTransition,
    NotFoundError,
    ServiceUnavailableError,
    YouExpressError,
)


def error_response(
    status_code: int,
    code: str,
    message: str,
    details: object | None = None,
) -> JSONResponse:
    error: dict[str, object] = {
        "code": code,
        "message": message,
    }
    if details is not None:
        error["details"] = details
    payload = {"error": error}
    return JSONResponse(status_code=status_code, content=payload)


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(NotFoundError)
    async def handle_not_found(
        request: Request,
        exc: NotFoundError,
    ) -> JSONResponse:
        return error_response(404, exc.code, exc.message, exc.details)

    @app.exception_handler(InvalidStatusTransition)
    async def handle_invalid_status_transition(
        request: Request,
        exc: InvalidStatusTransition,
    ) -> JSONResponse:
        return error_response(409, exc.code, exc.message, exc.details)

    @app.exception_handler(ServiceUnavailableError)
    async def handle_service_unavailable(
        request: Request,
        exc: ServiceUnavailableError,
    ) -> JSONResponse:
        return error_response(503, exc.code, exc.message, exc.details)

    @app.exception_handler(BusinessRuleError)
    async def handle_business_rule(
        request: Request,
        exc: BusinessRuleError,
    ) -> JSONResponse:
        return error_response(422, exc.code, exc.message, exc.details)

    @app.exception_handler(YouExpressError)
    async def handle_application_error(
        request: Request,
        exc: YouExpressError,
    ) -> JSONResponse:
        return error_response(400, exc.code, exc.message, exc.details)

    @app.exception_handler(RequestValidationError)
    async def handle_validation_error(
        request: Request,
        exc: RequestValidationError,
    ) -> JSONResponse:
        return error_response(
            422,
            "VALIDATION_ERROR",
            "Les donnees fournies sont invalides.",
            exc.errors(),
        )

    @app.exception_handler(StarletteHTTPException)
    async def handle_http_exception(
        request: Request,
        exc: StarletteHTTPException,
    ) -> JSONResponse:
        code = f"HTTP_{exc.status_code}"
        return error_response(exc.status_code, code, str(exc.detail))