"""Rotas de cadastro, edição e consulta de disciplinas e salas."""
import sqlite3

from fastapi import APIRouter, Depends, status

from app.models.schemas import (
    DisciplinaCreate,
    DisciplinaResponse,
    SalaCreate,
    SalaResponse,
)
from app.routes.dependencies import get_current_user, get_db, require_admin
from app.services.academic_service import AcademicService

router = APIRouter(tags=["Cadastros"])


@router.post(
    "/disciplinas",
    response_model=DisciplinaResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_disciplina(
    payload: DisciplinaCreate,
    _admin: dict = Depends(require_admin),
    conn: sqlite3.Connection = Depends(get_db),
) -> dict:
    return AcademicService(conn).create_disciplina(payload.nome)


@router.put("/disciplinas/{disciplina_id}", response_model=DisciplinaResponse)
def update_disciplina(
    disciplina_id: int,
    payload: DisciplinaCreate,
    _admin: dict = Depends(require_admin),
    conn: sqlite3.Connection = Depends(get_db),
) -> dict:
    return AcademicService(conn).update_disciplina(disciplina_id, payload.nome)


@router.get("/disciplinas", response_model=list[DisciplinaResponse])
def list_disciplinas(
    _user: dict = Depends(get_current_user),
    conn: sqlite3.Connection = Depends(get_db),
) -> list[dict]:
    return AcademicService(conn).list_disciplinas()


@router.post(
    "/salas",
    response_model=SalaResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_sala(
    payload: SalaCreate,
    _admin: dict = Depends(require_admin),
    conn: sqlite3.Connection = Depends(get_db),
) -> dict:
    return AcademicService(conn).create_sala(payload.nome, payload.modalidade)


@router.put("/salas/{sala_id}", response_model=SalaResponse)
def update_sala(
    sala_id: int,
    payload: SalaCreate,
    _admin: dict = Depends(require_admin),
    conn: sqlite3.Connection = Depends(get_db),
) -> dict:
    return AcademicService(conn).update_sala(sala_id, payload.nome, payload.modalidade)


@router.get("/salas", response_model=list[SalaResponse])
def list_salas(
    _user: dict = Depends(get_current_user),
    conn: sqlite3.Connection = Depends(get_db),
) -> list[dict]:
    return AcademicService(conn).list_salas()
