"""Repositório de apresentações, bancas e agendamentos."""
import json
import sqlite3

from app.config import STATUS_AGENDADA, STATUS_PENDENTE

_SELECT_PRESENTATIONS = (
    "SELECT id, titulo, aluno_id, orientador_id, disciplina_id, "
    "status, inicio, fim, sala_id FROM apresentacoes"
)


class PresentationRepository:
    def __init__(self, conn: sqlite3.Connection) -> None:
        self._conn = conn

    def create(
        self,
        titulo: str,
        aluno_id: int,
        orientador_id: int,
        disciplina_id: int,
        avaliadores_ids: list[int],
    ) -> dict:
        cursor = self._conn.execute(
            """
            INSERT INTO apresentacoes (titulo, aluno_id, orientador_id, disciplina_id, status)
            VALUES (?, ?, ?, ?, ?)
            """,
            (titulo, aluno_id, orientador_id, disciplina_id, STATUS_PENDENTE),
        )
        apresentacao_id = cursor.lastrowid
        self._insert_evaluators(apresentacao_id, avaliadores_ids)
        return {
            "id": apresentacao_id,
            "titulo": titulo,
            "aluno_id": aluno_id,
            "orientador_id": orientador_id,
            "disciplina_id": disciplina_id,
            "avaliadores_ids": list(avaliadores_ids),
            "status": STATUS_PENDENTE,
            "inicio": None,
            "fim": None,
            "sala_id": None,
        }

    def update(
        self,
        apresentacao_id: int,
        titulo: str,
        aluno_id: int,
        orientador_id: int,
        disciplina_id: int,
        avaliadores_ids: list[int],
    ) -> dict | None:
        self._conn.execute(
            """
            UPDATE apresentacoes
            SET titulo = ?, aluno_id = ?, orientador_id = ?, disciplina_id = ?
            WHERE id = ?
            """,
            (titulo, aluno_id, orientador_id, disciplina_id, apresentacao_id),
        )
        self._conn.execute(
            "DELETE FROM banca_avaliadores WHERE apresentacao_id = ?",
            (apresentacao_id,),
        )
        self._insert_evaluators(apresentacao_id, avaliadores_ids)
        return self.get_by_id(apresentacao_id)

    def _insert_evaluators(self, apresentacao_id: int, avaliadores_ids: list[int]) -> None:
        banca_rows = [
            (apresentacao_id, avaliador_id, idx)
            for idx, avaliador_id in enumerate(avaliadores_ids)
        ]
        self._conn.executemany(
            """
            INSERT INTO banca_avaliadores (apresentacao_id, avaliador_id, ordem)
            VALUES (?, ?, ?)
            """,
            banca_rows,
        )

    def get_by_id(self, apresentacao_id: int) -> dict | None:
        row = self._conn.execute(
            _SELECT_PRESENTATIONS + " WHERE id = ?",
            (apresentacao_id,),
        ).fetchone()
        if row is None:
            return None
        return self._attach_evaluators([row])[0]

    def update_schedule(
        self,
        apresentacao_id: int,
        status: str,
        inicio: str | None,
        fim: str | None,
        sala_id: int | None,
    ) -> None:
        self._conn.execute(
            """
            UPDATE apresentacoes
            SET status = ?, inicio = ?, fim = ?, sala_id = ?
            WHERE id = ?
            """,
            (status, inicio, fim, sala_id, apresentacao_id),
        )

    def find_overlapping_scheduled(
        self,
        inicio: str,
        fim: str,
        exclude_id: int,
    ) -> list[dict]:
        """Retorna apresentações agendadas cujo intervalo [inicio, fim) sobrepõe o informado."""
        rows = self._conn.execute(
            _SELECT_PRESENTATIONS
            + " WHERE status = ? AND id != ? AND inicio < ? AND fim > ?",
            (STATUS_AGENDADA, exclude_id, fim, inicio),
        ).fetchall()
        return self._attach_evaluators(rows)

    def list_filtered(
        self,
        *,
        scope_aluno_id: int | None = None,
        scope_orientador_id: int | None = None,
        scope_avaliador_id: int | None = None,
        disciplina_id: int | None = None,
        aluno_id: int | None = None,
        professor_id: int | None = None,
        data: str | None = None,
        status: str | None = None,
    ) -> list[dict]:
        rows = self._conn.execute(
            _SELECT_PRESENTATIONS
            + """
            WHERE (? IS NULL OR aluno_id = ?)
              AND (? IS NULL OR orientador_id = ?)
              AND (? IS NULL OR EXISTS (
                    SELECT 1 FROM banca_avaliadores b
                    WHERE b.apresentacao_id = apresentacoes.id AND b.avaliador_id = ?
                  ))
              AND (? IS NULL OR disciplina_id = ?)
              AND (? IS NULL OR aluno_id = ?)
              AND (? IS NULL OR orientador_id = ? OR EXISTS (
                    SELECT 1 FROM banca_avaliadores b
                    WHERE b.apresentacao_id = apresentacoes.id AND b.avaliador_id = ?
                  ))
              AND (? IS NULL OR substr(inicio, 1, 10) = ?)
              AND (? IS NULL OR status = ?)
            ORDER BY id ASC
            """,
            (
                scope_aluno_id,
                scope_aluno_id,
                scope_orientador_id,
                scope_orientador_id,
                scope_avaliador_id,
                scope_avaliador_id,
                disciplina_id,
                disciplina_id,
                aluno_id,
                aluno_id,
                professor_id,
                professor_id,
                professor_id,
                data,
                data,
                status,
                status,
            ),
        ).fetchall()
        return self._attach_evaluators(rows)

    def _attach_evaluators(self, rows: list[sqlite3.Row]) -> list[dict]:
        if not rows:
            return []
        ids = [row["id"] for row in rows]
        banca_rows = self._conn.execute(
            """
            SELECT apresentacao_id, avaliador_id
            FROM banca_avaliadores
            WHERE apresentacao_id IN (SELECT value FROM json_each(?))
            ORDER BY apresentacao_id ASC, ordem ASC
            """,
            (json.dumps(ids),),
        ).fetchall()

        evaluators_by_presentation: dict[int, list[int]] = {pid: [] for pid in ids}
        for banca_row in banca_rows:
            evaluators_by_presentation[banca_row["apresentacao_id"]].append(
                banca_row["avaliador_id"]
            )

        result: list[dict] = []
        for row in rows:
            item = dict(row)
            item["avaliadores_ids"] = evaluators_by_presentation[row["id"]]
            result.append(item)
        return result
