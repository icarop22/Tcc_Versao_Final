"""Rotas de apresentações, edição, agendamento, cancelamento, conclusão e consulta."""
import sqlite3

from fastapi import APIRouter, Depends, status

from app.models.schemas import (
    AgendamentoRequest,
    ApresentacaoCreate,
    ApresentacaoQueryFilters,
    ApresentacaoResponse,
)
from app.routes.dependencies import get_current_user, get_db, require_admin
from app.services.academic_service import AcademicService
from app.services.query_service import QueryService
from app.services.scheduling_service import SchedulingService

router = APIRouter(prefix="/apresentacoes", tags=["Apresentações"])


@router.post(
    "",
    response_model=ApresentacaoResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_apresentacao(
    payload: ApresentacaoCreate,
    _admin: dict = Depends(require_admin),
    conn: sqlite3.Connection = Depends(get_db),
) -> dict:
    return AcademicService(conn).create_apresentacao(
        titulo=payload.titulo,
        aluno_id=payload.aluno_id,
        orientador_id=payload.orientador_id,
        disciplina_id=payload.disciplina_id,
        avaliadores_ids=payload.avaliadores_ids,
    )


@router.put("/{apresentacao_id}", response_model=ApresentacaoResponse)
def update_apresentacao(
    apresentacao_id: int,
    payload: ApresentacaoCreate,
    _admin: dict = Depends(require_admin),
    conn: sqlite3.Connection = Depends(get_db),
) -> dict:
    return AcademicService(conn).update_apresentacao(
        apresentacao_id=apresentacao_id,
        titulo=payload.titulo,
        aluno_id=payload.aluno_id,
        orientador_id=payload.orientador_id,
        disciplina_id=payload.disciplina_id,
        avaliadores_ids=payload.avaliadores_ids,
    )


@router.get("", response_model=list[ApresentacaoResponse])
def list_apresentacoes(
    filters: ApresentacaoQueryFilters = Depends(),
    user: dict = Depends(get_current_user),
    conn: sqlite3.Connection = Depends(get_db),
) -> list[dict]:
    return QueryService(conn).list_presentations(user, filters)


@router.post(
    "/{apresentacao_id}/agendamento",
    response_model=ApresentacaoResponse,
    status_code=status.HTTP_201_CREATED,
)
def schedule_apresentacao(
    apresentacao_id: int,
    payload: AgendamentoRequest,
    _admin: dict = Depends(require_admin),
    conn: sqlite3.Connection = Depends(get_db),
) -> dict:
    return SchedulingService(conn).schedule(
        apresentacao_id=apresentacao_id,
        inicio=payload.inicio,
        fim=payload.fim,
        sala_id=payload.sala_id,
    )


@router.put(
    "/{apresentacao_id}/agendamento",
    response_model=ApresentacaoResponse,
)
def reschedule_apresentacao(
    apresentacao_id: int,
    payload: AgendamentoRequest,
    _admin: dict = Depends(require_admin),
    conn: sqlite3.Connection = Depends(get_db),
) -> dict:
    return SchedulingService(conn).reschedule(
        apresentacao_id=apresentacao_id,
        inicio=payload.inicio,
        fim=payload.fim,
        sala_id=payload.sala_id,
    )


@router.delete(
    "/{apresentacao_id}/agendamento",
    response_model=ApresentacaoResponse,
)
def cancel_apresentacao(
    apresentacao_id: int,
    _admin: dict = Depends(require_admin),
    conn: sqlite3.Connection = Depends(get_db),
) -> dict:
    return SchedulingService(conn).cancel(apresentacao_id)


@router.post(
    "/{apresentacao_id}/concluir",
    response_model=ApresentacaoResponse,
)
def complete_apresentacao(
    apresentacao_id: int,
    _admin: dict = Depends(require_admin),
    conn: sqlite3.Connection = Depends(get_db),
) -> dict:
    return SchedulingService(conn).complete(apresentacao_id)
