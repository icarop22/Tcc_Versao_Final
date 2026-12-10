from fastapi import APIRouter, Depends, Response

from app.models.schemas import LoginEntrada, TokenSaida, UsuarioSaida
from app.routes.deps import conexao, token_atual, usuario_atual
from app.services import auth

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login", response_model=TokenSaida)
def login(dados: LoginEntrada, conn=Depends(conexao)):
    return auth.login(conn, dados.email, dados.senha)


@router.post("/logout", status_code=204, dependencies=[Depends(usuario_atual)])
def logout(token: str = Depends(token_atual), conn=Depends(conexao)):
    auth.logout(conn, token)
    return Response(status_code=204)


@router.get("/me", response_model=UsuarioSaida)
def eu(usuario=Depends(usuario_atual)):
    return dict(usuario)
