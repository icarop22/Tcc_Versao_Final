"""Testes de autenticação, hash de senha e controle de sessão (RF01, RNF01)."""
import sqlite3
import time

import pytest


@pytest.mark.parametrize(
    ("email", "senha", "perfil"),
    [
        ("admin@teste.com", "Admin#123", "admin"),
        ("aluno1@teste.com", "Senha#123", "aluno"),
        ("aluno2@teste.com", "Senha#123", "aluno"),
        ("orient1@teste.com", "Senha#123", "orientador"),
        ("orient2@teste.com", "Senha#123", "orientador"),
        ("aval1@teste.com", "Senha#123", "avaliador"),
        ("aval2@teste.com", "Senha#123", "avaliador"),
    ],
)
def test_login_todos_usuarios_iniciais(client, email, senha, perfil):
    resp = client.post("/auth/login", json={"email": email, "senha": senha})
    assert resp.status_code == 200
    body = resp.json()
    assert body["token_type"] == "bearer"
    assert body["perfil"] == perfil
    assert isinstance(body["access_token"], str) and len(body["access_token"]) >= 20


def test_login_credenciais_invalidas(client):
    assert client.post("/auth/login", json={"email": "admin@teste.com", "senha": "errada"}).status_code == 401
    assert client.post("/auth/login", json={"email": "inexistente@teste.com", "senha": "Admin#123"}).status_code == 401


def test_senhas_armazenadas_com_hash_e_nao_texto_puro(client, db_path):
    conn = sqlite3.connect(db_path)
    rows = conn.execute("SELECT email, senha_hash FROM usuarios").fetchall()
    conn.close()
    assert len(rows) == 7
    for _, senha_hash in rows:
        assert "Admin#123" not in senha_hash
        assert "Senha#123" not in senha_hash
        assert "$" in senha_hash


def test_logout_invalida_token(client):
    login_resp = client.post("/auth/login", json={"email": "admin@teste.com", "senha": "Admin#123"})
    headers = {"Authorization": f"Bearer {login_resp.json()['access_token']}"}

    assert client.get("/disciplinas", headers=headers).status_code == 200
    assert client.post("/auth/logout", headers=headers).status_code == 204
    assert client.get("/disciplinas", headers=headers).status_code == 401
    assert client.post("/auth/logout", headers=headers).status_code == 401


@pytest.mark.parametrize(
    "headers",
    [
        {},
        {"Authorization": "Basic abc123"},
        {"Authorization": "Bearer "},
        {"Authorization": "Bearer token_falso"},
    ],
)
def test_rotas_protegidas_recusam_token_ausente_ou_invalido(client, headers):
    resp = client.get("/disciplinas", headers=headers)
    assert resp.status_code == 401


def test_token_expirado_retorna_401(client, monkeypatch):
    agora = time.time()
    monkeypatch.setattr("app.services.auth_service.time.time", lambda: agora)
    resp = client.post("/auth/login", json={"email": "aluno1@teste.com", "senha": "Senha#123"})
    headers = {"Authorization": f"Bearer {resp.json()['access_token']}"}

    assert client.get("/salas", headers=headers).status_code == 200

    # Avança 61 minutos
    monkeypatch.setattr("app.services.auth_service.time.time", lambda: agora + 61 * 60)
    assert client.get("/salas", headers=headers).status_code == 401


def test_erro_422_nao_ecoa_senha_enviada(client):
    resp = client.post("/auth/login", json={"email": "", "senha": "SegredoSuperConfidencial"})
    assert resp.status_code == 422
    assert "SegredoSuperConfidencial" not in resp.text
