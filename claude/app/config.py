import os
from pathlib import Path

DATABASE_PADRAO = Path(__file__).resolve().parent.parent / "tcc.db"
TOKEN_MINUTOS = 60


def caminho_banco() -> str:
    return os.environ.get("TCC_DB", str(DATABASE_PADRAO))
