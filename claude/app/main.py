from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.errors import ErroNegocio
from app.routes import apresentacoes, auth, disciplinas, salas, usuarios
from app.services.inicializacao import inicializar_banco


def tratar_erro_negocio(request: Request, erro: ErroNegocio):
    cabecalhos = {"WWW-Authenticate": "Bearer"} if erro.status == 401 else None
    return JSONResponse({"detail": erro.mensagem}, status_code=erro.status, headers=cabecalhos)


def tratar_erro_validacao(request: Request, erro: RequestValidationError):
    # Não devolve o valor recebido, para não ecoar senhas na resposta.
    detalhes = [
        {"loc": list(e["loc"]), "msg": e["msg"], "type": e["type"]} for e in erro.errors()
    ]
    return JSONResponse({"detail": detalhes}, status_code=422)


def criar_app() -> FastAPI:
    inicializar_banco()
    app = FastAPI(title="Agendamento de apresentações de TCC")
    app.add_exception_handler(ErroNegocio, tratar_erro_negocio)
    app.add_exception_handler(RequestValidationError, tratar_erro_validacao)
    app.include_router(auth.router)
    app.include_router(usuarios.router)
    app.include_router(disciplinas.router)
    app.include_router(salas.router)
    app.include_router(apresentacoes.router)
    return app


app = criar_app()
