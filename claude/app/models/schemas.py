"""Modelos de entrada e saída da API."""
import re
from datetime import date, datetime
from typing import Annotated, Literal

from pydantic import AfterValidator, BaseModel, Field, StringConstraints, model_validator


def _utf8_valido(valor: str) -> str:
    try:
        valor.encode()
    except UnicodeEncodeError:
        raise ValueError("texto com caracteres inválidos")
    return valor


Texto = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1, max_length=200),
    AfterValidator(_utf8_valido),
]
# A senha não pode ter os espaços removidos.
Senha = Annotated[
    str, StringConstraints(min_length=1, max_length=200), AfterValidator(_utf8_valido)
]
# Limite do INTEGER do SQLite; strict recusa "2", 2.0 e true.
Id = Annotated[int, Field(strict=True, ge=1, le=2**63 - 1)]


def _data_hora(valor: str) -> str:
    if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}", valor):
        raise ValueError("use o formato AAAA-MM-DDTHH:MM:SS")
    datetime.fromisoformat(valor)  # recusa datas inexistentes
    return valor


# Mantida como texto: nesse formato a ordem alfabética é a ordem cronológica.
DataHora = Annotated[str, AfterValidator(_data_hora)]


def _data(valor: str) -> str:
    if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", valor):
        raise ValueError("use o formato AAAA-MM-DD")
    date.fromisoformat(valor)
    return valor


Data = Annotated[str, AfterValidator(_data)]
Status = Literal["pendente", "agendada", "concluida", "cancelada"]


class LoginEntrada(BaseModel):
    email: Texto
    senha: Senha


class TokenSaida(BaseModel):
    access_token: str
    token_type: Literal["bearer"]
    perfil: str


Perfil = Literal["aluno", "orientador", "avaliador", "admin"]
Email = Annotated[Texto, StringConstraints(pattern=r"^[^@\s]+@[^@\s]+$")]
NovaSenha = Annotated[Senha, StringConstraints(min_length=8)]


class UsuarioSaida(BaseModel):
    id: int
    nome: str
    email: str | None
    perfil: str


class UsuarioEdicao(BaseModel):
    nome: Texto
    email: Email
    perfil: Perfil
    senha: NovaSenha | None = None


class UsuarioEntrada(UsuarioEdicao):
    senha: NovaSenha


class DisciplinaEntrada(BaseModel):
    nome: Texto


class DisciplinaSaida(BaseModel):
    id: int
    nome: str


class SalaEntrada(BaseModel):
    nome: Texto
    modalidade: Literal["presencial", "remota"]


class SalaSaida(BaseModel):
    id: int
    nome: str
    modalidade: str


class ApresentacaoEntrada(BaseModel):
    titulo: Texto
    aluno_id: Id
    orientador_id: Id
    disciplina_id: Id
    avaliadores_ids: Annotated[list[Id], Field(min_length=1, max_length=20)]


class ApresentacaoSaida(BaseModel):
    id: int
    titulo: str
    aluno_id: int
    orientador_id: int
    disciplina_id: int
    avaliadores_ids: list[int]
    status: str
    inicio: str | None
    fim: str | None
    sala_id: int | None


IdConsulta = Annotated[int, Field(ge=1, le=2**63 - 1)]


class FiltrosApresentacao(BaseModel):
    disciplina_id: IdConsulta | None = None
    aluno_id: IdConsulta | None = None
    professor_id: IdConsulta | None = None
    data: Data | None = None
    status: Status | None = None


class AgendamentoEntrada(BaseModel):
    inicio: DataHora
    fim: DataHora
    sala_id: Id

    @model_validator(mode="after")
    def fim_depois_do_inicio(self):
        if self.fim <= self.inicio:
            raise ValueError("fim deve ser posterior a inicio")
        return self
