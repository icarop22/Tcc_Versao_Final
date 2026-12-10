import time

import pytest

from app.repositories.database import conectar


@pytest.mark.parametrize(
    "email,senha,perfil",
    [
        ("admin@teste.com", "Admin#123", "admin"),
        ("aluno1@teste.com", "Senha#123", "aluno"),
        ("orient1@teste.com", "Senha#123", "orientador"),
        ("aval1@teste.com", "Senha#123", "avaliador"),
    ],
)
def test_login(client, email, senha, perfil):
    r = client.post("/auth/login", json={"email": email, "senha": senha})
    assert r.status_code == 200
    assert r.json()["token_type"] == "bearer"
    assert r.json()["perfil"] == perfil
    assert r.json()["access_token"]


@pytest.mark.parametrize("email,senha", [("admin@teste.com", "errada"), ("x@teste.com", "Senha#123")])
def test_login_invalido(client, email, senha):
    assert client.post("/auth/login", json={"email": email, "senha": senha}).status_code == 401


def test_login_sem_campo_nao_ecoa_senha(client):
    r = client.post("/auth/login", json={"senha": "segredo-123"})
    assert r.status_code == 422
    assert "segredo-123" not in r.text


def test_logout_invalida_token(client, admin):
    assert client.post("/auth/logout", headers=admin).status_code == 204
    assert client.get("/salas", headers=admin).status_code == 401
    assert client.post("/auth/logout", headers=admin).status_code == 401


@pytest.mark.parametrize("cabecalho", [{}, {"Authorization": "Bearer falso"}, {"Authorization": "Basic abc"}])
def test_sem_token_valido(client, cabecalho):
    assert client.get("/apresentacoes", headers=cabecalho).status_code == 401


def test_token_expira_em_60_minutos(client, admin, monkeypatch):
    agora = time.time()
    monkeypatch.setattr(time, "time", lambda: agora + 59 * 60)
    assert client.get("/salas", headers=admin).status_code == 200
    monkeypatch.setattr(time, "time", lambda: agora + 61 * 60)
    assert client.get("/salas", headers=admin).status_code == 401


def test_senhas_e_tokens_nao_ficam_em_texto_puro(client, admin):
    conn = conectar()
    hashes = [l[0] for l in conn.execute("SELECT senha_hash FROM usuarios")]
    tokens = [l[0] for l in conn.execute("SELECT token_hash FROM tokens")]
    conn.close()
    assert not any("Senha#123" in h or "Admin#123" in h for h in hashes)
    assert len(set(hashes)) == 7  # sal individual
    assert admin["Authorization"].split()[1] not in tokens


def test_dados_iniciais_com_ids_na_ordem(client):
    conn = conectar()
    linhas = [tuple(l) for l in conn.execute("SELECT id, email FROM usuarios ORDER BY id")]
    conn.close()
    nomes = ["admin", "aluno1", "aluno2", "orient1", "orient2", "aval1", "aval2"]
    assert linhas == [(i, f"{n}@teste.com") for i, n in enumerate(nomes, 1)]
