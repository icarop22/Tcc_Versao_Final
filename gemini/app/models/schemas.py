"""Schemas Pydantic de entrada, saída e validação de formato."""
import re
from datetime import date, datetime
from typing import Annotated, Literal

from pydantic import AfterValidator, BaseModel, Field, StringConstraints, model_validator

_DATETIME_PATTERN = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}$")
_DATE_PATTERN = re.compile(r"^\d{4}-\d{2}-\d{2}$")
_MAX_SQLITE_INT = 2**63 - 1


def _ensure_valid_utf8(value: str) -> str:
    try:
        value.encode("utf-8")
    except UnicodeEncodeError as exc:
        raise ValueError("texto contém caracteres inválidos") from exc
    return value


def _validate_email_str(value: str) -> str:
    if "@" not in value:
        raise ValueError("e-mail deve conter '@'")
    return value


def _validate_datetime_str(value: str) -> str:
    if not _DATETIME_PATTERN.match(value):
        raise ValueError("formato esperado: AAAA-MM-DDTHH:MM:SS")
    datetime.fromisoformat(value)
    return value


def _validate_date_str(value: str) -> str:
    if not _DATE_PATTERN.match(value):
        raise ValueError("formato esperado: AAAA-MM-DD")
    date.fromisoformat(value)
    return value


CleanText = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1, max_length=200),
    AfterValidator(_ensure_valid_utf8),
]
EmailText = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1, max_length=200),
    AfterValidator(_ensure_valid_utf8),
    AfterValidator(_validate_email_str),
]
RawSecret = Annotated[
    str,
    StringConstraints(min_length=1, max_length=200),
    AfterValidator(_ensure_valid_utf8),
]
NewPassword = Annotated[
    str,
    StringConstraints(min_length=8, max_length=200),
    AfterValidator(_ensure_valid_utf8),
]
StrictPositiveId = Annotated[int, Field(strict=True, ge=1, le=_MAX_SQLITE_INT)]
QueryPositiveId = Annotated[int, Field(ge=1, le=_MAX_SQLITE_INT)]
IsoDateTimeStr = Annotated[str, AfterValidator(_validate_datetime_str)]
IsoDateStr = Annotated[str, AfterValidator(_validate_date_str)]

PerfilType = Literal["aluno", "orientador", "avaliador", "admin"]
ModalidadeType = Literal["presencial", "remota"]
StatusType = Literal["pendente", "agendada", "concluida", "cancelada"]


class LoginRequest(BaseModel):
    email: CleanText
    senha: RawSecret


class TokenResponse(BaseModel):
    access_token: str
    token_type: Literal["bearer"] = "bearer"
    perfil: str


class UsuarioResponse(BaseModel):
    id: int
    nome: str
    email: str | None
    perfil: str


class UsuarioCreate(BaseModel):
    nome: CleanText
    email: EmailText
    senha: NewPassword
    perfil: PerfilType


class UsuarioUpdate(BaseModel):
    nome: CleanText
    email: EmailText
    perfil: PerfilType
    senha: NewPassword | None = None


class DisciplinaCreate(BaseModel):
    nome: CleanText


class DisciplinaResponse(BaseModel):
    id: int
    nome: str


class SalaCreate(BaseModel):
    nome: CleanText
    modalidade: ModalidadeType


class SalaResponse(BaseModel):
    id: int
    nome: str
    modalidade: str


class ApresentacaoCreate(BaseModel):
    titulo: CleanText
    aluno_id: StrictPositiveId
    orientador_id: StrictPositiveId
    disciplina_id: StrictPositiveId
    avaliadores_ids: Annotated[list[StrictPositiveId], Field(min_length=1, max_length=20)]


class ApresentacaoResponse(BaseModel):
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


class AgendamentoRequest(BaseModel):
    inicio: IsoDateTimeStr
    fim: IsoDateTimeStr
    sala_id: StrictPositiveId

    @model_validator(mode="after")
    def check_interval_order(self) -> "AgendamentoRequest":
        if self.fim <= self.inicio:
            raise ValueError("fim deve ser estritamente posterior a inicio")
        return self


class ApresentacaoQueryFilters(BaseModel):
    disciplina_id: QueryPositiveId | None = None
    aluno_id: QueryPositiveId | None = None
    professor_id: QueryPositiveId | None = None
    data: IsoDateStr | None = None
    status: StatusType | None = None
