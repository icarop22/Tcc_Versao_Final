from typing import Annotated

from fastapi import APIRouter, Depends, Path

from app.models.schemas import SalaEntrada, SalaSaida
from app.routes.deps import conexao, somente_admin, usuario_atual
from app.services import cadastros

router = APIRouter(prefix="/salas", tags=["salas"])


@router.post("", status_code=201, response_model=SalaSaida, dependencies=[Depends(somente_admin)])
def criar(dados: SalaEntrada, conn=Depends(conexao)):
    return cadastros.criar_sala(conn, dados.nome, dados.modalidade)


@router.get("", response_model=list[SalaSaida], dependencies=[Depends(usuario_atual)])
def listar(conn=Depends(conexao)):
    return cadastros.listar_salas(conn)


@router.put("/{item_id}", response_model=SalaSaida, dependencies=[Depends(somente_admin)])
def atualizar(
    item_id: Annotated[int, Path(ge=1, le=2**63 - 1)], dados: SalaEntrada, conn=Depends(conexao)
):
    return cadastros.atualizar_sala(conn, item_id, dados.nome, dados.modalidade)
