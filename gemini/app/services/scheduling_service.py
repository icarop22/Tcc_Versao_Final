"""Serviço de agendamento, verificação de conflitos e ciclo de vida da apresentação."""
import sqlite3

from app.config import (
    MODALIDADE_PRESENCIAL,
    STATUS_AGENDADA,
    STATUS_CANCELADA,
    STATUS_CONCLUIDA,
    STATUS_PENDENTE,
)
from app.exceptions import ConflictError, DomainValidationError, NotFoundError
from app.repositories.academic_repository import SalaRepository
from app.repositories.connection import atomic_transaction
from app.repositories.presentation_repository import PresentationRepository

_SCHEDULABLE_STATUSES = frozenset({STATUS_PENDENTE, STATUS_CANCELADA})


class SchedulingService:
    def __init__(self, conn: sqlite3.Connection) -> None:
        self._conn = conn
        self._salas = SalaRepository(conn)
        self._presentations = PresentationRepository(conn)

    def schedule(self, apresentacao_id: int, inicio: str, fim: str, sala_id: int) -> dict:
        with atomic_transaction(self._conn):
            presentation = self._require_presentation(apresentacao_id)
            if presentation["status"] not in _SCHEDULABLE_STATUSES:
                raise ConflictError(
                    f"Apresentação com status '{presentation['status']}' não pode ser agendada"
                )
            return self._apply_schedule(presentation, inicio, fim, sala_id)

    def reschedule(self, apresentacao_id: int, inicio: str, fim: str, sala_id: int) -> dict:
        with atomic_transaction(self._conn):
            presentation = self._require_scheduled(apresentacao_id)
            return self._apply_schedule(presentation, inicio, fim, sala_id)

    def cancel(self, apresentacao_id: int) -> dict:
        with atomic_transaction(self._conn):
            self._require_scheduled(apresentacao_id)
            self._presentations.update_schedule(
                apresentacao_id, STATUS_CANCELADA, None, None, None
            )
            return self._require_presentation(apresentacao_id)

    def complete(self, apresentacao_id: int) -> dict:
        with atomic_transaction(self._conn):
            presentation = self._require_scheduled(apresentacao_id)
            self._presentations.update_schedule(
                apresentacao_id,
                STATUS_CONCLUIDA,
                presentation["inicio"],
                presentation["fim"],
                presentation["sala_id"],
            )
            return self._require_presentation(apresentacao_id)

    def _require_presentation(self, apresentacao_id: int) -> dict:
        presentation = self._presentations.get_by_id(apresentacao_id)
        if presentation is None:
            raise NotFoundError("Apresentação não encontrada")
        return presentation

    def _require_scheduled(self, apresentacao_id: int) -> dict:
        presentation = self._require_presentation(apresentacao_id)
        if presentation["status"] != STATUS_AGENDADA:
            raise ConflictError("A apresentação precisa estar agendada para esta operação")
        return presentation

    def _apply_schedule(
        self,
        presentation: dict,
        inicio: str,
        fim: str,
        sala_id: int,
    ) -> dict:
        sala = self._salas.get_by_id(sala_id)
        if sala is None:
            raise DomainValidationError(f"sala_id: sala {sala_id} inexistente")

        self._ensure_no_conflicts(presentation, inicio, fim, sala)
        self._presentations.update_schedule(
            presentation["id"], STATUS_AGENDADA, inicio, fim, sala_id
        )
        return self._require_presentation(presentation["id"])

    def _ensure_no_conflicts(
        self,
        presentation: dict,
        inicio: str,
        fim: str,
        sala: dict,
    ) -> None:
        target_participants = self._extract_participants(presentation)
        overlapping = self._presentations.find_overlapping_scheduled(
            inicio=inicio,
            fim=fim,
            exclude_id=presentation["id"],
        )
        for other in overlapping:
            if target_participants & self._extract_participants(other):
                raise ConflictError(
                    f"Conflito de horário de participante com a apresentação {other['id']}"
                )
            if (
                sala["modalidade"] == MODALIDADE_PRESENCIAL
                and other["sala_id"] == sala["id"]
            ):
                raise ConflictError(
                    f"Conflito de sala presencial com a apresentação {other['id']}"
                )

    @staticmethod
    def _extract_participants(presentation: dict) -> set[int]:
        """Unifica todos os envolvidos independentemente de serem orientadores ou avaliadores."""
        return {
            presentation["aluno_id"],
            presentation["orientador_id"],
            *presentation["avaliadores_ids"],
        }
