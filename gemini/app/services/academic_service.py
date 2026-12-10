"""Serviço de cadastros acadêmicos: disciplinas, salas e apresentações."""
import sqlite3

from app.config import (
    ROLE_ALUNO,
    ROLE_AVALIADOR,
    ROLE_ORIENTADOR,
    STATUS_AGENDADA,
    STATUS_CONCLUIDA,
)
from app.exceptions import ConflictError, DomainValidationError, NotFoundError
from app.repositories.academic_repository import DisciplinaRepository, SalaRepository
from app.repositories.connection import atomic_transaction
from app.repositories.presentation_repository import PresentationRepository
from app.repositories.user_repository import UserRepository

_ALLOWED_EVALUATOR_ROLES = frozenset({ROLE_AVALIADOR, ROLE_ORIENTADOR})
_LOCKED_PRESENTATION_STATUSES = frozenset({STATUS_AGENDADA, STATUS_CONCLUIDA})


class AcademicService:
    def __init__(self, conn: sqlite3.Connection) -> None:
        self._conn = conn
        self._users = UserRepository(conn)
        self._disciplinas = DisciplinaRepository(conn)
        self._salas = SalaRepository(conn)
        self._presentations = PresentationRepository(conn)

    def create_disciplina(self, nome: str) -> dict:
        with atomic_transaction(self._conn):
            return self._disciplinas.create(nome)

    def update_disciplina(self, disciplina_id: int, nome: str) -> dict:
        with atomic_transaction(self._conn):
            if self._disciplinas.get_by_id(disciplina_id) is None:
                raise NotFoundError("Disciplina não encontrada")
            return self._disciplinas.update(disciplina_id, nome)

    def list_disciplinas(self) -> list[dict]:
        return self._disciplinas.list_all()

    def create_sala(self, nome: str, modalidade: str) -> dict:
        with atomic_transaction(self._conn):
            return self._salas.create(nome, modalidade)

    def update_sala(self, sala_id: int, nome: str, modalidade: str) -> dict:
        with atomic_transaction(self._conn):
            current = self._salas.get_by_id(sala_id)
            if current is None:
                raise NotFoundError("Sala não encontrada")
            if (
                modalidade != current["modalidade"]
                and self._salas.has_scheduled_presentation(sala_id)
            ):
                raise ConflictError(
                    "Não é possível alterar a modalidade de uma sala com apresentação agendada"
                )
            return self._salas.update(sala_id, nome, modalidade)

    def list_salas(self) -> list[dict]:
        return self._salas.list_all()

    def create_apresentacao(
        self,
        titulo: str,
        aluno_id: int,
        orientador_id: int,
        disciplina_id: int,
        avaliadores_ids: list[int],
    ) -> dict:
        with atomic_transaction(self._conn):
            self._validate_presentation_references(
                aluno_id=aluno_id,
                orientador_id=orientador_id,
                disciplina_id=disciplina_id,
                avaliadores_ids=avaliadores_ids,
            )
            return self._presentations.create(
                titulo=titulo,
                aluno_id=aluno_id,
                orientador_id=orientador_id,
                disciplina_id=disciplina_id,
                avaliadores_ids=avaliadores_ids,
            )

    def update_apresentacao(
        self,
        apresentacao_id: int,
        titulo: str,
        aluno_id: int,
        orientador_id: int,
        disciplina_id: int,
        avaliadores_ids: list[int],
    ) -> dict:
        with atomic_transaction(self._conn):
            current = self._presentations.get_by_id(apresentacao_id)
            if current is None:
                raise NotFoundError("Apresentação não encontrada")
            if current["status"] in _LOCKED_PRESENTATION_STATUSES:
                raise ConflictError(
                    f"Apresentação com status '{current['status']}' não pode ser editada"
                )
            self._validate_presentation_references(
                aluno_id=aluno_id,
                orientador_id=orientador_id,
                disciplina_id=disciplina_id,
                avaliadores_ids=avaliadores_ids,
            )
            updated = self._presentations.update(
                apresentacao_id=apresentacao_id,
                titulo=titulo,
                aluno_id=aluno_id,
                orientador_id=orientador_id,
                disciplina_id=disciplina_id,
                avaliadores_ids=avaliadores_ids,
            )
            return updated

    def _validate_presentation_references(
        self,
        aluno_id: int,
        orientador_id: int,
        disciplina_id: int,
        avaliadores_ids: list[int],
    ) -> None:
        self._validate_user_role(aluno_id, {ROLE_ALUNO}, "aluno_id")
        self._validate_user_role(orientador_id, {ROLE_ORIENTADOR}, "orientador_id")
        if self._disciplinas.get_by_id(disciplina_id) is None:
            raise DomainValidationError(f"disciplina_id: disciplina {disciplina_id} inexistente")
        self._validate_evaluators(orientador_id, avaliadores_ids)

    def _validate_user_role(
        self,
        user_id: int,
        expected_roles: set[str] | frozenset[str],
        field_name: str,
    ) -> None:
        user = self._users.get_by_id(user_id)
        if user is None:
            raise DomainValidationError(f"{field_name}: usuário {user_id} inexistente")
        if user["perfil"] not in expected_roles:
            raise DomainValidationError(
                f"{field_name}: perfil '{user['perfil']}' incompatível"
            )

    def _validate_evaluators(
        self,
        orientador_id: int,
        avaliadores_ids: list[int],
    ) -> None:
        if len(set(avaliadores_ids)) != len(avaliadores_ids):
            raise DomainValidationError("avaliadores_ids: não são permitidos ids duplicados")
        if orientador_id in avaliadores_ids:
            raise DomainValidationError(
                "avaliadores_ids: o orientador não pode compor a própria banca como avaliador"
            )
        for avaliador_id in avaliadores_ids:
            self._validate_user_role(
                avaliador_id,
                _ALLOWED_EVALUATOR_ROLES,
                "avaliadores_ids",
            )
