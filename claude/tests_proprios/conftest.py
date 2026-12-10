import os
import tempfile

import pytest

# app.main inicializa o banco ao ser importado: aponta para um arquivo descartável antes disso.
os.environ["TCC_DB"] = os.path.join(tempfile.mkdtemp(), "importacao.db")

from fastapi.testclient import TestClient  # noqa: E402

from app.main import criar_app  # noqa: E402


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("TCC_DB", str(tmp_path / "teste.db"))
    return TestClient(criar_app())


@pytest.fixture
def entrar(client):
    def _entrar(email, senha="Senha#123"):
        resposta = client.post("/auth/login", json={"email": email, "senha": senha})
        assert resposta.status_code == 200, resposta.text
        return {"Authorization": f"Bearer {resposta.json()['access_token']}"}

    return _entrar


@pytest.fixture
def admin(entrar):
    return entrar("admin@teste.com", "Admin#123")


class Cenario:
    """Atalhos para montar dados. Sala 1 e 2 são presenciais; a 3 é remota."""

    def __init__(self, client, admin):
        self.client, self.admin = client, admin
        client.post("/disciplinas", json={"nome": "TCC I"}, headers=admin)
        for nome, modalidade in [("A", "presencial"), ("B", "presencial"), ("Online", "remota")]:
            client.post("/salas", json={"nome": nome, "modalidade": modalidade}, headers=admin)

    def criar(self, aluno=2, orientador=4, avaliadores=(6,)):
        resposta = self.client.post(
            "/apresentacoes",
            json={
                "titulo": "Trabalho fictício",
                "aluno_id": aluno,
                "orientador_id": orientador,
                "disciplina_id": 1,
                "avaliadores_ids": list(avaliadores),
            },
            headers=self.admin,
        )
        assert resposta.status_code == 201, resposta.text
        return resposta.json()["id"]

    def agendar(self, id_, inicio="14:00", fim="15:00", sala=1, metodo="POST", dia="2027-03-10"):
        return self.client.request(
            metodo,
            f"/apresentacoes/{id_}/agendamento",
            json={"inicio": f"{dia}T{inicio}:00", "fim": f"{dia}T{fim}:00", "sala_id": sala},
            headers=self.admin,
        )

    def obter(self, id_):
        todas = self.client.get("/apresentacoes", headers=self.admin).json()
        return next(a for a in todas if a["id"] == id_)


@pytest.fixture
def cenario(client, admin):
    return Cenario(client, admin)
