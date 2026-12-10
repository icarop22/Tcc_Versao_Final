"""Erros de negócio, independentes do protocolo HTTP."""


class ErroNegocio(Exception):
    status = 400

    def __init__(self, mensagem: str):
        super().__init__(mensagem)
        self.mensagem = mensagem


class NaoAutenticado(ErroNegocio):
    status = 401


class SemPermissao(ErroNegocio):
    status = 403


class NaoEncontrado(ErroNegocio):
    status = 404


class Conflito(ErroNegocio):
    status = 409


class DadosInvalidos(ErroNegocio):
    status = 422
