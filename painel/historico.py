"""Histórico das coletas, em SQLite próprio do painel."""
import json
import os
import sqlite3
from contextlib import closing
from datetime import datetime


def _conectar() -> sqlite3.Connection:
    conn = sqlite3.connect(os.environ.get("PAINEL_DB", "painel.db"))
    conn.execute(
        "CREATE TABLE IF NOT EXISTS coletas ("
        "id INTEGER PRIMARY KEY, versao TEXT NOT NULL, data TEXT NOT NULL, dados TEXT NOT NULL)"
    )
    return conn


def gravar(versao: str, dados: dict) -> None:
    with closing(_conectar()) as conn, conn:
        conn.execute(
            "INSERT INTO coletas (versao, data, dados) VALUES (?, ?, ?)",
            (versao, datetime.now().strftime("%d-%m-%Y %H:%M:%S"), json.dumps(dados)),
        )


def listar(versao: str) -> list[dict]:
    """Da mais recente para a mais antiga."""
    with closing(_conectar()) as conn:
        linhas = conn.execute(
            "SELECT id, data, dados FROM coletas WHERE versao = ? ORDER BY id DESC", (versao,)
        ).fetchall()
    return [{"id": i, "data": d, **json.loads(j)} for i, d, j in linhas]


def ultima(versao: str) -> dict | None:
    todas = listar(versao)
    return todas[0] if todas else None
