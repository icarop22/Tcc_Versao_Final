"""Regras de agendamento, conflito e mudança de estado."""
from app.errors import Conflito, DadosInvalidos, NaoEncontrado
from app.repositories import apresentacoes, cadastros
from app.repositories.database import transacao


def _buscar(conn, id_: int) -> dict:
    apresentacao = apresentacoes.por_id(conn, id_)
    if apresentacao is None:
        raise NaoEncontrado("Apresentação não encontrada")
    return apresentacao


def _pessoas(apresentacao: dict) -> set[int]:
    """Cada pessoa conta uma vez, qualquer que seja o seu papel."""
    return {
        apresentacao["aluno_id"],
        apresentacao["orientador_id"],
        *apresentacao["avaliadores_ids"],
    }


def _exigir_sala(conn, sala_id: int):
    sala = cadastros.sala_por_id(conn, sala_id)
    if sala is None:
        raise DadosInvalidos(f"sala_id: sala {sala_id} não existe")
    return sala


def _verificar_conflito(conn, apresentacao: dict, inicio: str, fim: str, sala) -> None:
    for outra in apresentacoes.agendadas_sobrepostas(conn, inicio, fim, apresentacao["id"]):
        if _pessoas(apresentacao) & _pessoas(outra):
            raise Conflito(f"Conflito de participante com a apresentação {outra['id']}")
        if sala["modalidade"] == "presencial" and outra["sala_id"] == sala["id"]:
            raise Conflito(f"Conflito de sala com a apresentação {outra['id']}")


def _gravar(conn, apresentacao, inicio, fim, sala_id) -> dict:
    sala = _exigir_sala(conn, sala_id)
    _verificar_conflito(conn, apresentacao, inicio, fim, sala)
    apresentacoes.atualizar_agendamento(conn, apresentacao["id"], "agendada", inicio, fim, sala_id)
    return apresentacoes.por_id(conn, apresentacao["id"])


def agendar(conn, id_: int, inicio: str, fim: str, sala_id: int) -> dict:
    with transacao(conn):
        apresentacao = _buscar(conn, id_)
        if apresentacao["status"] not in ("pendente", "cancelada"):
            raise Conflito(f"Não é possível agendar uma apresentação {apresentacao['status']}")
        return _gravar(conn, apresentacao, inicio, fim, sala_id)


def alterar(conn, id_: int, inicio: str, fim: str, sala_id: int) -> dict:
    with transacao(conn):
        apresentacao = _exigir_agendada(conn, id_)
        return _gravar(conn, apresentacao, inicio, fim, sala_id)


def _exigir_agendada(conn, id_: int) -> dict:
    apresentacao = _buscar(conn, id_)
    if apresentacao["status"] != "agendada":
        raise Conflito("A apresentação não está agendada")
    return apresentacao


def cancelar(conn, id_: int) -> dict:
    with transacao(conn):
        _exigir_agendada(conn, id_)
        apresentacoes.atualizar_agendamento(conn, id_, "cancelada", None, None, None)
        return apresentacoes.por_id(conn, id_)


def concluir(conn, id_: int) -> dict:
    with transacao(conn):
        a = _exigir_agendada(conn, id_)
        # Mantém data, horário e sala como histórico.
        apresentacoes.atualizar_agendamento(conn, id_, "concluida", a["inicio"], a["fim"], a["sala_id"])
        return apresentacoes.por_id(conn, id_)
