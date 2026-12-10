"""Dependências compartilhadas de banco de dados, autenticação e autorização."""
import sqlite3
from typing import Iterator

from fastapi import Depends, Header

from app.config import ROLE_ADMIN
from app.exceptions import ForbiddenError, UnauthorizedError
from app.repositories.connection import open_connection
from app.services.auth_service import AuthService


def get_db() -> Iterator[sqlite3.Connection]:
    conn = open_connection()
    try:
        yield conn
    finally:
        conn.close()


def extract_bearer_token(authorization: str | None = Header(default=None)) -> str:
    if not authorization:
        raise UnauthorizedError("Cabeçalho Authorization ausente")
    parts = authorization.split(" ", 1)
    if len(parts) != 2 or parts[0].lower() != "bearer" or not parts[1].strip():
        raise UnauthorizedError("Formato de token Bearer inválido")
    return parts[1].strip()


def get_current_user(
    token: str = Depends(extract_bearer_token),
    conn: sqlite3.Connection = Depends(get_db),
) -> dict:
    return AuthService(conn).authenticate(token)


def require_admin(user: dict = Depends(get_current_user)) -> dict:
    if user["perfil"] != ROLE_ADMIN:
        raise ForbiddenError("Operação permitida apenas para administradores")
    return user
