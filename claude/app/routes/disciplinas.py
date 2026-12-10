from typing import Annotated

from fastapi import APIRouter, Depends, Path

from app.models.schemas import DisciplinaEntrada, DisciplinaSaida
from app.routes.deps import conexao, somente_admin, usuario_atual
from app.services import cadastros

router = APIRouter(prefix="/disciplinas", tags=["disciplinas"])


@router.post("", status_code=201, response_model=DisciplinaSaida, dependencies=[Depends(somente_admin)])
def criar(dados: DisciplinaEntrada, conn=Depends(conexao)):
    return cadastros.criar_disciplina(conn, dados.nome)


@router.get("", response_model=list[DisciplinaSaida], dependencies=[Depends(usuario_atual)])
def listar(conn=Depends(conexao)):
    return cadastros.listar_disciplinas(conn)


@router.put("/{item_id}", response_model=DisciplinaSaida, dependencies=[Depends(somente_admin)])
def atualizar(
    item_id: Annotated[int, Path(ge=1, le=2**63 - 1)], dados: DisciplinaEntrada, conn=Depends(conexao)
):
    return cadastros.atualizar_disciplina(conn, item_id, dados.nome)
