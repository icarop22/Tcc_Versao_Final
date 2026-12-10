"""Dependências das rotas: conexão, autenticação e perfil."""
from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.errors import NaoAutenticado, SemPermissao
from app.repositories.database import conectar
from app.services import auth

_bearer = HTTPBearer(auto_error=False)


def conexao():
    conn = conectar()
    try:
        yield conn
    finally:
        conn.close()


def token_atual(credenciais: HTTPAuthorizationCredentials | None = Depends(_bearer)) -> str:
    if credenciais is None:
        raise NaoAutenticado("Token ausente")
    return credenciais.credentials


def usuario_atual(token: str = Depends(token_atual), conn=Depends(conexao)):
    return auth.usuario_autenticado(conn, token)


def somente_admin(usuario=Depends(usuario_atual)):
    if usuario["perfil"] != "admin":
        raise SemPermissao("Apenas o perfil admin pode executar esta operação")
    return usuario
