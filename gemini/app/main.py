"""Ponto de entrada da aplicação FastAPI."""
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.exceptions import AppError
from app.repositories.connection import initialize_database
from app.routes import academic_routes, auth_routes, presentation_routes, user_routes


def _handle_app_error(_request: Request, exc: AppError) -> JSONResponse:
    headers = {"WWW-Authenticate": "Bearer"} if exc.status_code == 401 else None
    return JSONResponse(
        content={"detail": exc.message},
        status_code=exc.status_code,
        headers=headers,
    )


def _handle_validation_error(
    _request: Request,
    exc: RequestValidationError,
) -> JSONResponse:
    # Omite o valor bruto recebido para evitar exposição de credenciais nas respostas 422.
    sanitized = [
        {"loc": list(err["loc"]), "msg": err["msg"], "type": err["type"]}
        for err in exc.errors()
    ]
    return JSONResponse(content={"detail": sanitized}, status_code=422)


def create_app() -> FastAPI:
    initialize_database()
    application = FastAPI(title="Sistema de Agendamento de Apresentações de TCC")
    application.add_exception_handler(AppError, _handle_app_error)
    application.add_exception_handler(RequestValidationError, _handle_validation_error)
    application.include_router(auth_routes.router)
    application.include_router(user_routes.router)
    application.include_router(academic_routes.router)
    application.include_router(presentation_routes.router)
    return application


app = create_app()
