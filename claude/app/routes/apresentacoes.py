from typing import Annotated

from fastapi import APIRouter, Depends, Path, Query

from app.models.schemas import AgendamentoEntrada, ApresentacaoEntrada, ApresentacaoSaida, FiltrosApresentacao
from app.routes.deps import conexao, somente_admin, usuario_atual
from app.services import agendamento, cadastros, consulta

router = APIRouter(prefix="/apresentacoes", tags=["apresentacoes"])

ApresentacaoId = Annotated[int, Path(ge=-(2**63), le=2**63 - 1)]


@router.get("", response_model=list[ApresentacaoSaida])
def listar(
    filtros: Annotated[FiltrosApresentacao, Query()],
    usuario=Depends(usuario_atual),
    conn=Depends(conexao),
):
    return consulta.listar_apresentacoes(conn, usuario, filtros.model_dump())


@router.post("", status_code=201, response_model=ApresentacaoSaida, dependencies=[Depends(somente_admin)])
def criar(dados: ApresentacaoEntrada, conn=Depends(conexao)):
    return cadastros.criar_apresentacao(conn, **dados.model_dump())


@router.put("/{apresentacao_id}", response_model=ApresentacaoSaida, dependencies=[Depends(somente_admin)])
def editar(apresentacao_id: ApresentacaoId, dados: ApresentacaoEntrada, conn=Depends(conexao)):
    return cadastros.atualizar_apresentacao(conn, apresentacao_id, **dados.model_dump())


@router.post(
    "/{apresentacao_id}/agendamento",
    status_code=201,
    response_model=ApresentacaoSaida,
    dependencies=[Depends(somente_admin)],
)
def agendar(apresentacao_id: ApresentacaoId, dados: AgendamentoEntrada, conn=Depends(conexao)):
    return agendamento.agendar(conn, apresentacao_id, **dados.model_dump())


@router.put(
    "/{apresentacao_id}/agendamento",
    response_model=ApresentacaoSaida,
    dependencies=[Depends(somente_admin)],
)
def alterar(apresentacao_id: ApresentacaoId, dados: AgendamentoEntrada, conn=Depends(conexao)):
    return agendamento.alterar(conn, apresentacao_id, **dados.model_dump())


@router.delete(
    "/{apresentacao_id}/agendamento",
    response_model=ApresentacaoSaida,
    dependencies=[Depends(somente_admin)],
)
def cancelar(apresentacao_id: ApresentacaoId, conn=Depends(conexao)):
    return agendamento.cancelar(conn, apresentacao_id)


@router.post(
    "/{apresentacao_id}/concluir",
    response_model=ApresentacaoSaida,
    dependencies=[Depends(somente_admin)],
)
def concluir(apresentacao_id: ApresentacaoId, conn=Depends(conexao)):
    return agendamento.concluir(conn, apresentacao_id)
