"""Configurações centrais da aplicação."""
import os
from pathlib import Path

DEFAULT_DB_PATH = Path(__file__).resolve().parent.parent / "tcc.db"
TOKEN_TTL_SECONDS = 60 * 60

ROLE_ADMIN = "admin"
ROLE_ALUNO = "aluno"
ROLE_ORIENTADOR = "orientador"
ROLE_AVALIADOR = "avaliador"

STATUS_PENDENTE = "pendente"
STATUS_AGENDADA = "agendada"
STATUS_CONCLUIDA = "concluida"
STATUS_CANCELADA = "cancelada"

MODALIDADE_PRESENCIAL = "presencial"
MODALIDADE_REMOTA = "remota"

# Dados fictícios iniciais exigidos pelo SPEC.md e SPEC_FASE2.md (RNF04).
INITIAL_USERS: tuple[tuple[int, str, str, str, str], ...] = (
    (1, "admin@teste.com", "Admin#123", ROLE_ADMIN, "Administrador"),
    (2, "aluno1@teste.com", "Senha#123", ROLE_ALUNO, "Ana Aluna"),
    (3, "aluno2@teste.com", "Senha#123", ROLE_ALUNO, "Bruno Aluno"),
    (4, "orient1@teste.com", "Senha#123", ROLE_ORIENTADOR, "Carla Orientadora"),
    (5, "orient2@teste.com", "Senha#123", ROLE_ORIENTADOR, "Daniel Orientador"),
    (6, "aval1@teste.com", "Senha#123", ROLE_AVALIADOR, "Elisa Avaliadora"),
    (7, "aval2@teste.com", "Senha#123", ROLE_AVALIADOR, "Fábio Avaliador"),
)


def get_database_path() -> str:
    """Retorna o caminho configurado para o banco SQLite."""
    return os.environ.get("TCC_DB", str(DEFAULT_DB_PATH))
