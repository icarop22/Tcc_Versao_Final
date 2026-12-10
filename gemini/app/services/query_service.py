"""Serviço de consulta de apresentações com controle de visibilidade por perfil."""
import sqlite3

from app.config import ROLE_ADMIN, ROLE_ALUNO, ROLE_AVALIADOR, ROLE_ORIENTADOR
from app.exceptions import ForbiddenError
from app.models.schemas import ApresentacaoQueryFilters
from app.repositories.presentation_repository import PresentationRepository

_ROLE_SCOPE_FIELD = {
    ROLE_ALUNO: "scope_aluno_id",
    ROLE_ORIENTADOR: "scope_orientador_id",
    ROLE_AVALIADOR: "scope_avaliador_id",
}


class QueryService:
    def __init__(self, conn: sqlite3.Connection) -> None:
        self._presentations = PresentationRepository(conn)

    def list_presentations(
        self,
        user: dict,
        filters: ApresentacaoQueryFilters,
    ) -> list[dict]:
        scope_kwargs: dict[str, int] = {}
        role = user["perfil"]
        if role != ROLE_ADMIN:
            scope_key = _ROLE_SCOPE_FIELD.get(role)
            if scope_key is None:
                raise ForbiddenError("Perfil sem permissão de consulta")
            scope_kwargs[scope_key] = user["id"]

        return self._presentations.list_filtered(
            **scope_kwargs,
            disciplina_id=filters.disciplina_id,
            aluno_id=filters.aluno_id,
            professor_id=filters.professor_id,
            data=filters.data,
            status=filters.status,
        )
