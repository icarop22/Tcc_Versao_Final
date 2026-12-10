"""Criação do esquema e carga dos dados iniciais (fictícios)."""
from app.repositories import usuarios
from app.repositories.database import ESQUEMA, conectar, transacao
from app.security import gerar_hash_senha

USUARIOS_INICIAIS = [
    (1, "Administrador", "admin@teste.com", "Admin#123", "admin"),
    (2, "Ana Aluna", "aluno1@teste.com", "Senha#123", "aluno"),
    (3, "Bruno Aluno", "aluno2@teste.com", "Senha#123", "aluno"),
    (4, "Carla Orientadora", "orient1@teste.com", "Senha#123", "orientador"),
    (5, "Daniel Orientador", "orient2@teste.com", "Senha#123", "orientador"),
    (6, "Elisa Avaliadora", "aval1@teste.com", "Senha#123", "avaliador"),
    (7, "Fábio Avaliador", "aval2@teste.com", "Senha#123", "avaliador"),
]


def _migrar(conn) -> None:
    """Acrescenta o nome a bancos criados antes da fase 2."""
    if usuarios.tem_coluna_nome(conn):
        return
    usuarios.criar_coluna_nome(conn)
    for _, nome, email, _, _ in USUARIOS_INICIAIS:
        usuarios.nomear(conn, email, nome)


def inicializar_banco() -> None:
    conn = conectar()
    try:
        conn.executescript(ESQUEMA)
        with transacao(conn):
            _migrar(conn)
            if not usuarios.existe_algum(conn):
                for id_, nome, email, senha, perfil in USUARIOS_INICIAIS:
                    usuarios.inserir(conn, email, gerar_hash_senha(senha), perfil, nome, id_)
    finally:
        conn.close()
