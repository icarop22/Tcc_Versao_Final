"""Consulta de apresentações com a visibilidade de cada perfil."""
from app.errors import SemPermissao
from app.repositories import apresentacoes

_RESTRICAO = {"aluno": "do_aluno", "orientador": "do_orientador", "avaliador": "do_avaliador"}


def listar_apresentacoes(conn, usuario, filtros: dict) -> list[dict]:
    restricao = {}
    if usuario["perfil"] != "admin":
        chave = _RESTRICAO.get(usuario["perfil"])
        if chave is None:  # por segurança, perfil desconhecido não vê nada
            raise SemPermissao("Perfil sem permissão")
        restricao[chave] = usuario["id"]
    return apresentacoes.listar(conn, **restricao, **filtros)
