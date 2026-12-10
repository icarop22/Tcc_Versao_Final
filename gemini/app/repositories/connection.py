"""Gerenciamento de conexões, esquema, migração e transações SQLite."""
import sqlite3
from contextlib import contextmanager
from typing import Iterator

from app.config import INITIAL_USERS, get_database_path
from app.security import hash_password

DDL_SCHEMA = """
CREATE TABLE IF NOT EXISTS usuarios (
    id INTEGER PRIMARY KEY,
    nome TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    senha_hash TEXT NOT NULL,
    perfil TEXT NOT NULL CHECK (perfil IN ('aluno', 'orientador', 'avaliador', 'admin'))
);

CREATE TABLE IF NOT EXISTS sessoes (
    token_hash TEXT PRIMARY KEY,
    usuario_id INTEGER NOT NULL REFERENCES usuarios(id) ON DELETE CASCADE,
    expira_em REAL NOT NULL
);

CREATE TABLE IF NOT EXISTS disciplinas (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS salas (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT NOT NULL,
    modalidade TEXT NOT NULL CHECK (modalidade IN ('presencial', 'remota'))
);

CREATE TABLE IF NOT EXISTS apresentacoes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    titulo TEXT NOT NULL,
    aluno_id INTEGER NOT NULL REFERENCES usuarios(id),
    orientador_id INTEGER NOT NULL REFERENCES usuarios(id),
    disciplina_id INTEGER NOT NULL REFERENCES disciplinas(id),
    status TEXT NOT NULL DEFAULT 'pendente'
        CHECK (status IN ('pendente', 'agendada', 'concluida', 'cancelada')),
    inicio TEXT,
    fim TEXT,
    sala_id INTEGER REFERENCES salas(id)
);

CREATE TABLE IF NOT EXISTS banca_avaliadores (
    apresentacao_id INTEGER NOT NULL REFERENCES apresentacoes(id) ON DELETE CASCADE,
    avaliador_id INTEGER NOT NULL REFERENCES usuarios(id),
    ordem INTEGER NOT NULL,
    PRIMARY KEY (apresentacao_id, avaliador_id)
);

CREATE INDEX IF NOT EXISTS idx_apresentacoes_status_intervalo
    ON apresentacoes (status, inicio, fim);

CREATE INDEX IF NOT EXISTS idx_banca_avaliador
    ON banca_avaliadores (avaliador_id);
"""


def open_connection() -> sqlite3.Connection:
    """Abre conexão SQLite com chaves estrangeiras ativas e controle transacional explícito."""
    conn = sqlite3.connect(
        get_database_path(),
        timeout=10.0,
        isolation_level=None,
        check_same_thread=False,
    )
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


@contextmanager
def atomic_transaction(conn: sqlite3.Connection) -> Iterator[None]:
    """Executa bloco sob bloqueio imediato de escrita para evitar condições de corrida."""
    conn.execute("BEGIN IMMEDIATE")
    try:
        yield
    except BaseException:
        conn.execute("ROLLBACK")
        raise
    conn.execute("COMMIT")


def _migrate_users_table(conn: sqlite3.Connection) -> None:
    """Migra bancos da fase 1 adicionando a coluna nome e preenchendo usuários existentes."""
    columns = {
        row["name"]
        for row in conn.execute("PRAGMA table_info(usuarios)").fetchall()
    }
    if "nome" in columns:
        return

    conn.execute("ALTER TABLE usuarios ADD COLUMN nome TEXT NOT NULL DEFAULT ''")
    for user_id, _email, _raw_pass, _perfil, nome in INITIAL_USERS:
        conn.execute(
            "UPDATE usuarios SET nome = ? WHERE id = ?",
            (nome, user_id),
        )
    conn.execute("UPDATE usuarios SET nome = email WHERE nome = ''")


def initialize_database() -> None:
    """Garante tabelas, migração da fase 2 e carga dos usuários iniciais quando vazio."""
    conn = open_connection()
    try:
        conn.executescript(DDL_SCHEMA)
        with atomic_transaction(conn):
            _migrate_users_table(conn)
            row = conn.execute("SELECT COUNT(*) AS total FROM usuarios").fetchone()
            if row["total"] == 0:
                records = [
                    (user_id, nome, email, hash_password(raw_pass), perfil)
                    for user_id, email, raw_pass, perfil, nome in INITIAL_USERS
                ]
                conn.executemany(
                    "INSERT INTO usuarios (id, nome, email, senha_hash, perfil) "
                    "VALUES (?, ?, ?, ?, ?)",
                    records,
                )
    finally:
        conn.close()
