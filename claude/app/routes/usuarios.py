from typing import Annotated

from fastapi import APIRouter, Depends, Path

from app.models.schemas import UsuarioEdicao, UsuarioEntrada, UsuarioSaida
from app.routes.deps import conexao, somente_admin, usuario_atual
from app.services import usuarios

router = APIRouter(prefix="/usuarios", tags=["usuarios"])


@router.get("", response_model=list[UsuarioSaida])
def listar(solicitante=Depends(usuario_atual), conn=Depends(conexao)):
    return usuarios.listar(conn, solicitante)


@router.post("", status_code=201, response_model=UsuarioSaida, dependencies=[Depends(somente_admin)])
def criar(dados: UsuarioEntrada, conn=Depends(conexao)):
    return usuarios.criar(conn, **dados.model_dump())


@router.put("/{usuario_id}", response_model=UsuarioSaida)
def atualizar(
    usuario_id: Annotated[int, Path(ge=1, le=2**63 - 1)],
    dados: UsuarioEdicao,
    solicitante=Depends(somente_admin),
    conn=Depends(conexao),
):
    return usuarios.atualizar(conn, solicitante, usuario_id, **dados.model_dump())
