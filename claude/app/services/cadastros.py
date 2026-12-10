from app.errors import Conflito, DadosInvalidos, NaoEncontrado
from app.repositories import apresentacoes, cadastros, usuarios
from app.repositories.database import transacao


def criar_disciplina(conn, nome: str) -> dict:
    return {"id": cadastros.inserir_disciplina(conn, nome), "nome": nome}


def listar_disciplinas(conn) -> list[dict]:
    return cadastros.listar_disciplinas(conn)


def listar_salas(conn) -> list[dict]:
    return cadastros.listar_salas(conn)


def criar_sala(conn, nome: str, modalidade: str) -> dict:
    return {"id": cadastros.inserir_sala(conn, nome, modalidade), "nome": nome, "modalidade": modalidade}


def _exigir_usuario(conn, id_: int, perfis: tuple[str, ...], campo: str) -> None:
    usuario = usuarios.por_id(conn, id_)
    if usuario is None or usuario["perfil"] not in perfis:
        raise DadosInvalidos(f"{campo}: não há usuário {' ou '.join(perfis)} com id {id_}")


def atualizar_disciplina(conn, id_: int, nome: str) -> dict:
    with transacao(conn):
        if cadastros.disciplina_por_id(conn, id_) is None:
            raise NaoEncontrado("Disciplina não encontrada")
        cadastros.atualizar_disciplina(conn, id_, nome)
    return {"id": id_, "nome": nome}


def atualizar_sala(conn, id_: int, nome: str, modalidade: str) -> dict:
    with transacao(conn):
        sala = cadastros.sala_por_id(conn, id_)
        if sala is None:
            raise NaoEncontrado("Sala não encontrada")
        if sala["modalidade"] != modalidade and apresentacoes.sala_tem_agendada(conn, id_):
            raise Conflito("Há apresentação agendada nesta sala; a modalidade não pode mudar")
        cadastros.atualizar_sala(conn, id_, nome, modalidade)
    return {"id": id_, "nome": nome, "modalidade": modalidade}


def _validar_banca(orientador_id: int, avaliadores_ids: list[int]) -> None:
    if len(set(avaliadores_ids)) != len(avaliadores_ids):
        raise DadosInvalidos("avaliadores_ids: há ids repetidos")
    if orientador_id in avaliadores_ids:
        raise DadosInvalidos("avaliadores_ids: o orientador não pode ser avaliador da mesma apresentação")


def _validar_referencias(conn, aluno_id, orientador_id, disciplina_id, avaliadores_ids) -> None:
    _exigir_usuario(conn, aluno_id, ("aluno",), "aluno_id")
    _exigir_usuario(conn, orientador_id, ("orientador",), "orientador_id")
    # Um orientador também é professor e pode avaliar outros trabalhos.
    for avaliador_id in avaliadores_ids:
        _exigir_usuario(conn, avaliador_id, ("avaliador", "orientador"), "avaliadores_ids")
    if cadastros.disciplina_por_id(conn, disciplina_id) is None:
        raise DadosInvalidos(f"disciplina_id: disciplina {disciplina_id} não existe")


def criar_apresentacao(conn, titulo, aluno_id, orientador_id, disciplina_id, avaliadores_ids) -> dict:
    _validar_banca(orientador_id, avaliadores_ids)
    with transacao(conn):
        _validar_referencias(conn, aluno_id, orientador_id, disciplina_id, avaliadores_ids)
        id_ = apresentacoes.inserir(conn, titulo, aluno_id, orientador_id, disciplina_id, avaliadores_ids)
        return apresentacoes.por_id(conn, id_)


def atualizar_apresentacao(
    conn, id_, titulo, aluno_id, orientador_id, disciplina_id, avaliadores_ids
) -> dict:
    _validar_banca(orientador_id, avaliadores_ids)
    with transacao(conn):
        atual = apresentacoes.por_id(conn, id_)
        if atual is None:
            raise NaoEncontrado("Apresentação não encontrada")
        if atual["status"] in ("agendada", "concluida"):
            raise Conflito(f"Não é possível editar uma apresentação {atual['status']}")
        _validar_referencias(conn, aluno_id, orientador_id, disciplina_id, avaliadores_ids)
        apresentacoes.atualizar(
            conn, id_, titulo, aluno_id, orientador_id, disciplina_id, avaliadores_ids
        )
        return apresentacoes.por_id(conn, id_)
