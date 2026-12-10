"""Rotas de autenticação (login, logout e perfil atual)."""
import sqlite3

from fastapi import APIRouter, Depends, Response, status

from app.models.schemas import LoginRequest, TokenResponse, UsuarioResponse
from app.routes.dependencies import extract_bearer_token, get_current_user, get_db
from app.services.auth_service import AuthService

router = APIRouter(prefix="/auth", tags=["Autenticação"])


@router.post("/login", response_model=TokenResponse)
def login(
    payload: LoginRequest,
    conn: sqlite3.Connection = Depends(get_db),
) -> dict:
    return AuthService(conn).login(payload.email, payload.senha)


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(
    _user: dict = Depends(get_current_user),
    token: str = Depends(extract_bearer_token),
    conn: sqlite3.Connection = Depends(get_db),
) -> Response:
    AuthService(conn).logout(token)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/me", response_model=UsuarioResponse)
def get_me(user: dict = Depends(get_current_user)) -> dict:
    return user
