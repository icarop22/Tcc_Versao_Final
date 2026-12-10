"""Fixtures compartilhadas para a suíte de testes próprios da versão Gemini."""
import pytest
from fastapi.testclient import TestClient

from app.main import create_app


@pytest.fixture
def db_path(tmp_path, monkeypatch):
    path = tmp_path / "test_tcc.db"
    monkeypatch.setenv("TCC_DB", str(path))
    return path


@pytest.fixture
def client(db_path):
    application = create_app()
    with TestClient(application) as test_client:
        yield test_client


def auth_headers(client: TestClient, email: str, senha: str = "Senha#123") -> dict[str, str]:
    resp = client.post("/auth/login", json={"email": email, "senha": senha})
    assert resp.status_code == 200, resp.text
    token = resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def admin_headers(client):
    return auth_headers(client, "admin@teste.com", "Admin#123")


@pytest.fixture
def base_entities(client, admin_headers):
    disc1 = client.post("/disciplinas", json={"nome": "TCC I"}, headers=admin_headers).json()
    disc2 = client.post("/disciplinas", json={"nome": "TCC II"}, headers=admin_headers).json()
    sala_pres = client.post(
        "/salas",
        json={"nome": "Sala 101", "modalidade": "presencial"},
        headers=admin_headers,
    ).json()
    sala_pres2 = client.post(
        "/salas",
        json={"nome": "Sala 102", "modalidade": "presencial"},
        headers=admin_headers,
    ).json()
    sala_rem = client.post(
        "/salas",
        json={"nome": "Google Meet", "modalidade": "remota"},
        headers=admin_headers,
    ).json()
    return {
        "disc1": disc1,
        "disc2": disc2,
        "sala_pres": sala_pres,
        "sala_pres2": sala_pres2,
        "sala_rem": sala_rem,
    }
