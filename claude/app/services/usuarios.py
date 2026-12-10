"""Cadastro e edição de usuários."""
from app.errors import Conflito, NaoEncontrado
from app.repositories import apresentacoes, usuarios
from app.repositories.database import transacao
from app.security import gerar_hash_senha


def listar(conn, solicitante) -> list[dict]:
    todos = usuarios.listar(conn)
    if solicitante["perfil"] == "admin":
        return todos
    return [{**u, "email": None} for u in todos]


def _exigir_email_livre(conn, email: str, id_: int | None = None) -> None:
    dono = usuarios.por_email(conn, email)
    if dono is not None and dono["id"] != id_:
        raise Conflito("Já existe um usuário com este e-mail")


def criar(conn, nome: str, email: str, senha: str, perfil: str) -> dict:
    senha_hash = gerar_hash_senha(senha)
    with transacao(conn):
        _exigir_email_livre(conn, email)
        id_ = usuarios.inserir(conn, email, senha_hash, perfil, nome)
    return {"id": id_, "nome": nome, "email": email, "perfil": perfil}


def atualizar(conn, solicitante, id_: int, nome: str, email: str, perfil: str, senha: str | None) -> dict:
    senha_hash = gerar_hash_senha(senha) if senha is not None else None
    with transacao(conn):
        atual = usuarios.por_id(conn, id_)
        if atual is None:
            raise NaoEncontrado("Usuário não encontrado")
        _exigir_email_livre(conn, email, id_)
        if atual["perfil"] != perfil:
            if id_ == solicitante["id"]:
                raise Conflito("Não é possível mudar o próprio perfil")
            if apresentacoes.usuario_participa(conn, id_):
                raise Conflito("O usuário participa de apresentações; o perfil não pode mudar")
        usuarios.atualizar(conn, id_, nome, email, perfil, senha_hash)
    return {"id": id_, "nome": nome, "email": email, "perfil": perfil}
