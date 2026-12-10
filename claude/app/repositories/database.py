"""Conexão, esquema e transações do SQLite."""
import sqlite3
from contextlib import contextmanager

from app.config import caminho_banco

ESQUEMA = """
CREATE TABLE IF NOT EXISTS usuarios (
    id INTEGER PRIMARY KEY,
    email TEXT NOT NULL UNIQUE,
    senha_hash TEXT NOT NULL,
    perfil TEXT NOT NULL CHECK (perfil IN ('aluno', 'orientador', 'avaliador', 'admin')),
    nome TEXT NOT NULL DEFAULT ''
);
CREATE TABLE IF NOT EXISTS tokens (
    token_hash TEXT PRIMARY KEY,
    usuario_id INTEGER NOT NULL REFERENCES usuarios(id),
    expira_em REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS disciplinas (
    id INTEGER PRIMARY KEY,
    nome TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS salas (
    id INTEGER PRIMARY KEY,
    nome TEXT NOT NULL,
    modalidade TEXT NOT NULL CHECK (modalidade IN ('presencial', 'remota'))
);
CREATE TABLE IF NOT EXISTS apresentacoes (
    id INTEGER PRIMARY KEY,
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
CREATE TABLE IF NOT EXISTS apresentacao_avaliadores (
    apresentacao_id INTEGER NOT NULL REFERENCES apresentacoes(id),
    avaliador_id INTEGER NOT NULL REFERENCES usuarios(id),
    posicao INTEGER NOT NULL,
    PRIMARY KEY (apresentacao_id, avaliador_id)
);
"""


def conectar() -> sqlite3.Connection:
    # isolation_level=None: as transações são abertas explicitamente.
    # check_same_thread=False: o FastAPI pode usar threads diferentes na mesma requisição.
    conn = sqlite3.connect(
        caminho_banco(), timeout=10, isolation_level=None, check_same_thread=False
    )
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


@contextmanager
def transacao(conn: sqlite3.Connection):
    """Transação com bloqueio de escrita: verificação e gravação são atômicas."""
    conn.execute("BEGIN IMMEDIATE")
    try:
        yield
    except BaseException:
        conn.execute("ROLLBACK")
        raise
    conn.execute("COMMIT")
