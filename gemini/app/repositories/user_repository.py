"""Repositórios de usuários e sessões de autenticação."""
import sqlite3


class UserRepository:
    def __init__(self, conn: sqlite3.Connection) -> None:
        self._conn = conn

    def get_by_email(self, email: str) -> dict | None:
        row = self._conn.execute(
            "SELECT id, nome, email, senha_hash, perfil FROM usuarios WHERE email = ?",
            (email,),
        ).fetchone()
        return dict(row) if row is not None else None

    def get_by_id(self, user_id: int) -> dict | None:
        row = self._conn.execute(
            "SELECT id, nome, email, perfil FROM usuarios WHERE id = ?",
            (user_id,),
        ).fetchone()
        return dict(row) if row is not None else None

    def list_all(self) -> list[dict]:
        rows = self._conn.execute(
            "SELECT id, nome, email, perfil FROM usuarios ORDER BY id ASC"
        ).fetchall()
        return [dict(row) for row in rows]

    def create(self, nome: str, email: str, senha_hash: str, perfil: str) -> dict:
        cursor = self._conn.execute(
            "INSERT INTO usuarios (nome, email, senha_hash, perfil) VALUES (?, ?, ?, ?)",
            (nome, email, senha_hash, perfil),
        )
        return {
            "id": cursor.lastrowid,
            "nome": nome,
            "email": email,
            "perfil": perfil,
        }

    def update(
        self,
        user_id: int,
        nome: str,
        email: str,
        perfil: str,
        senha_hash: str | None = None,
    ) -> dict:
        if senha_hash is not None:
            self._conn.execute(
                "UPDATE usuarios SET nome = ?, email = ?, perfil = ?, senha_hash = ? "
                "WHERE id = ?",
                (nome, email, perfil, senha_hash, user_id),
            )
        else:
            self._conn.execute(
                "UPDATE usuarios SET nome = ?, email = ?, perfil = ? WHERE id = ?",
                (nome, email, perfil, user_id),
            )
        return {
            "id": user_id,
            "nome": nome,
            "email": email,
            "perfil": perfil,
        }

    def participates_in_presentation(self, user_id: int) -> bool:
        row = self._conn.execute(
            """
            SELECT 1 FROM apresentacoes
            WHERE aluno_id = ? OR orientador_id = ?
            UNION
            SELECT 1 FROM banca_avaliadores
            WHERE avaliador_id = ?
            LIMIT 1
            """,
            (user_id, user_id, user_id),
        ).fetchone()
        return row is not None


class SessionRepository:
    def __init__(self, conn: sqlite3.Connection) -> None:
        self._conn = conn

    def save(self, token_hash: str, user_id: int, expires_at: float) -> None:
        self._conn.execute(
            "INSERT INTO sessoes (token_hash, usuario_id, expira_em) VALUES (?, ?, ?)",
            (token_hash, user_id, expires_at),
        )

    def get_active_user(self, token_hash: str, now_ts: float) -> dict | None:
        row = self._conn.execute(
            """
            SELECT u.id, u.nome, u.email, u.perfil, s.expira_em
            FROM sessoes s
            INNER JOIN usuarios u ON u.id = s.usuario_id
            WHERE s.token_hash = ?
            """,
            (token_hash,),
        ).fetchone()
        if row is None:
            return None
        if row["expira_em"] <= now_ts:
            self.delete(token_hash)
            return None
        return {
            "id": row["id"],
            "nome": row["nome"],
            "email": row["email"],
            "perfil": row["perfil"],
        }

    def delete(self, token_hash: str) -> None:
        self._conn.execute(
            "DELETE FROM sessoes WHERE token_hash = ?",
            (token_hash,),
        )
