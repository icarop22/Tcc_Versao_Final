"""Repositórios de cadastros acadêmicos (disciplinas e salas)."""
import sqlite3

from app.config import STATUS_AGENDADA


class DisciplinaRepository:
    def __init__(self, conn: sqlite3.Connection) -> None:
        self._conn = conn

    def create(self, nome: str) -> dict:
        cursor = self._conn.execute(
            "INSERT INTO disciplinas (nome) VALUES (?)",
            (nome,),
        )
        return {"id": cursor.lastrowid, "nome": nome}

    def update(self, disciplina_id: int, nome: str) -> dict:
        self._conn.execute(
            "UPDATE disciplinas SET nome = ? WHERE id = ?",
            (nome, disciplina_id),
        )
        return {"id": disciplina_id, "nome": nome}

    def list_all(self) -> list[dict]:
        rows = self._conn.execute(
            "SELECT id, nome FROM disciplinas ORDER BY id ASC"
        ).fetchall()
        return [dict(row) for row in rows]

    def get_by_id(self, disciplina_id: int) -> dict | None:
        row = self._conn.execute(
            "SELECT id, nome FROM disciplinas WHERE id = ?",
            (disciplina_id,),
        ).fetchone()
        return dict(row) if row is not None else None


class SalaRepository:
    def __init__(self, conn: sqlite3.Connection) -> None:
        self._conn = conn

    def create(self, nome: str, modalidade: str) -> dict:
        cursor = self._conn.execute(
            "INSERT INTO salas (nome, modalidade) VALUES (?, ?)",
            (nome, modalidade),
        )
        return {"id": cursor.lastrowid, "nome": nome, "modalidade": modalidade}

    def update(self, sala_id: int, nome: str, modalidade: str) -> dict:
        self._conn.execute(
            "UPDATE salas SET nome = ?, modalidade = ? WHERE id = ?",
            (nome, modalidade, sala_id),
        )
        return {"id": sala_id, "nome": nome, "modalidade": modalidade}

    def has_scheduled_presentation(self, sala_id: int) -> bool:
        row = self._conn.execute(
            "SELECT 1 FROM apresentacoes WHERE sala_id = ? AND status = ? LIMIT 1",
            (sala_id, STATUS_AGENDADA),
        ).fetchone()
        return row is not None

    def list_all(self) -> list[dict]:
        rows = self._conn.execute(
            "SELECT id, nome, modalidade FROM salas ORDER BY id ASC"
        ).fetchall()
        return [dict(row) for row in rows]

    def get_by_id(self, sala_id: int) -> dict | None:
        row = self._conn.execute(
            "SELECT id, nome, modalidade FROM salas WHERE id = ?",
            (sala_id,),
        ).fetchone()
        return dict(row) if row is not None else None
