"""Rotas de consulta, cadastro e edição de usuários."""
import sqlite3

from fastapi import APIRouter, Depends, status

from app.models.schemas import UsuarioCreate, UsuarioResponse, UsuarioUpdate
from app.routes.dependencies import get_current_user, get_db, require_admin
from app.services.user_service import UserService

router = APIRouter(prefix="/usuarios", tags=["Usuários"])


@router.get("", response_model=list[UsuarioResponse])
def list_usuarios(
    user: dict = Depends(get_current_user),
    conn: sqlite3.Connection = Depends(get_db),
) -> list[dict]:
    return UserService(conn).list_users(user)


@router.post(
    "",
    response_model=UsuarioResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_usuario(
    payload: UsuarioCreate,
    _admin: dict = Depends(require_admin),
    conn: sqlite3.Connection = Depends(get_db),
) -> dict:
    return UserService(conn).create_user(
        nome=payload.nome,
        email=payload.email,
        senha=payload.senha,
        perfil=payload.perfil,
    )


@router.put("/{usuario_id}", response_model=UsuarioResponse)
def update_usuario(
    usuario_id: int,
    payload: UsuarioUpdate,
    admin: dict = Depends(require_admin),
    conn: sqlite3.Connection = Depends(get_db),
) -> dict:
    return UserService(conn).update_user(
        user_id=usuario_id,
        admin_user=admin,
        nome=payload.nome,
        email=payload.email,
        perfil=payload.perfil,
        senha=payload.senha,
    )
