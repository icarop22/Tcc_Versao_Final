"""Suíte independente (contrato HTTP). Roda contra o servidor em BASE_URL (padrão http://localhost:8000)."""
import itertools
import os
import uuid

import httpx
import pytest

BASE = os.environ.get("BASE_URL", "http://localhost:8000")
SENHAS = {
    "admin": ("admin@teste.com", "Admin#123"),
    "aluno1": ("aluno1@teste.com", "Senha#123"),
    "aluno2": ("aluno2@teste.com", "Senha#123"),
    "orient1": ("orient1@teste.com", "Senha#123"),
    "orient2": ("orient2@teste.com", "Senha#123"),
    "aval1": ("aval1@teste.com", "Senha#123"),
    "aval2": ("aval2@teste.com", "Senha#123"),
}
IDS = {"admin": 1, "aluno1": 2, "aluno2": 3, "orient1": 4, "orient2": 5, "aval1": 6, "aval2": 7}
_dias = itertools.count(0)


@pytest.fixture(scope="session")
def c():
    with httpx.Client(base_url=BASE, timeout=15) as cli:
        yield cli


def login(c, quem):
    email, senha = SENHAS[quem]
    r = c.post("/auth/login", json={"email": email, "senha": senha})
    assert r.status_code == 200, r.text
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


@pytest.fixture(scope="session")
def h(c):
    return {k: login(c, k) for k in SENHAS}


@pytest.fixture
def dia():
    """Dia exclusivo por teste, para que testes não interfiram entre si."""
    n = next(_dias)
    return f"{2031 + n // 300}-{(n % 300) // 28 % 12 + 1:02d}-{n % 28 + 1:02d}"


@pytest.fixture
def disc(c, h):
    r = c.post("/disciplinas", json={"nome": f"Disc {uuid.uuid4().hex[:8]}"}, headers=h["admin"])
    assert r.status_code == 201
    return r.json()["id"]


def nova_sala(c, h, modalidade="presencial"):
    r = c.post("/salas", json={"nome": f"S-{uuid.uuid4().hex[:8]}", "modalidade": modalidade}, headers=h["admin"])
    assert r.status_code == 201, r.text
    return r.json()["id"]


def nova_ap(c, h, disc, aluno="aluno1", orient="orient1", avals=("aval1",)):
    corpo = {"titulo": f"TCC {uuid.uuid4().hex[:6]}", "aluno_id": IDS[aluno], "orientador_id": IDS[orient],
             "disciplina_id": disc, "avaliadores_ids": [IDS[a] for a in avals]}
    r = c.post("/apresentacoes", json=corpo, headers=h["admin"])
    assert r.status_code == 201, r.text
    return r.json()


def agendar(c, h, ap_id, dia, ini, fim, sala, metodo="POST", quem="admin"):
    corpo = {"inicio": f"{dia}T{ini}:00", "fim": f"{dia}T{fim}:00", "sala_id": sala}
    return c.request(metodo, f"/apresentacoes/{ap_id}/agendamento", json=corpo, headers=h[quem])
