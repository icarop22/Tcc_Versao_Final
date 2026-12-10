"""Testes da Fase 2: nomes, migração automática, /auth/me e /usuarios."""
import sqlite3

import pytest

from app.main import create_app
from app.security import hash_password
from tests_proprios.conftest import auth_headers


def test_migracao_automatica_banco_fase1(tmp_path, monkeypatch):
    db_file = tmp_path / "fase1.db"
    conn = sqlite3.connect(db_file)
    conn.executescript(
        """
        CREATE TABLE usuarios (
            id INTEGER PRIMARY KEY,
            email TEXT NOT NULL UNIQUE,
            senha_hash TEXT NOT NULL,
            perfil TEXT NOT NULL CHECK (perfil IN ('aluno', 'orientador', 'avaliador', 'admin'))
        );
        """
    )
    h_admin = hash_password("Admin#123")
    h_user = hash_password("Senha#123")
    conn.executemany(
        "INSERT INTO usuarios (id, email, senha_hash, perfil) VALUES (?, ?, ?, ?)",
        [
            (1, "admin@teste.com", h_admin, "admin"),
            (2, "aluno1@teste.com", h_user, "aluno"),
            (3, "aluno2@teste.com", h_user, "aluno"),
            (4, "orient1@teste.com", h_user, "orientador"),
            (5, "orient2@teste.com", h_user, "orientador"),
            (6, "aval1@teste.com", h_user, "avaliador"),
            (7, "aval2@teste.com", h_user, "avaliador"),
            (8, "extra@teste.com", h_user, "aluno"),
        ],
    )
    conn.commit()
    conn.close()

    monkeypatch.setenv("TCC_DB", str(db_file))
    create_app()

    conn = sqlite3.connect(db_file)
    rows = conn.execute("SELECT id, nome FROM usuarios ORDER BY id ASC").fetchall()
    conn.close()
    assert rows == [
        (1, "Administrador"),
        (2, "Ana Aluna"),
        (3, "Bruno Aluno"),
        (4, "Carla Orientadora"),
        (5, "Daniel Orientador"),
        (6, "Elisa Avaliadora"),
        (7, "Fábio Avaliador"),
        (8, "extra@teste.com"),
    ]


@pytest.mark.parametrize(
    ("email", "senha", "expected_id", "expected_nome", "expected_perfil"),
    [
        ("admin@teste.com", "Admin#123", 1, "Administrador", "admin"),
        ("aluno1@teste.com", "Senha#123", 2, "Ana Aluna", "aluno"),
        ("orient1@teste.com", "Senha#123", 4, "Carla Orientadora", "orientador"),
        ("aval1@teste.com", "Senha#123", 6, "Elisa Avaliadora", "avaliador"),
    ],
)
def test_auth_me_retorna_dados_sem_senha(
    client, email, senha, expected_id, expected_nome, expected_perfil
):
    headers = auth_headers(client, email, senha)
    resp = client.get("/auth/me", headers=headers)
    assert resp.status_code == 200
    body = resp.json()
    assert body == {
        "id": expected_id,
        "nome": expected_nome,
        "email": email,
        "perfil": expected_perfil,
    }
    assert "senha" not in body and "senha_hash" not in body


def test_auth_me_recusa_sem_token_ou_apos_logout(client):
    assert client.get("/auth/me").status_code == 401
    headers = auth_headers(client, "admin@teste.com", "Admin#123")
    assert client.post("/auth/logout", headers=headers).status_code == 204
    assert client.get("/auth/me", headers=headers).status_code == 401


def test_listar_usuarios_visibilidade_email(client, admin_headers):
    assert client.get("/usuarios").status_code == 401

    resp_admin = client.get("/usuarios", headers=admin_headers)
    assert resp_admin.status_code == 200
    lista_admin = resp_admin.json()
    assert [u["id"] for u in lista_admin] == [1, 2, 3, 4, 5, 6, 7]
    assert lista_admin[0] == {
        "id": 1,
        "nome": "Administrador",
        "email": "admin@teste.com",
        "perfil": "admin",
    }
    assert all("senha" not in u and "senha_hash" not in u for u in lista_admin)

    for email in ("aluno1@teste.com", "orient1@teste.com", "aval1@teste.com"):
        headers = auth_headers(client, email)
        resp = client.get("/usuarios", headers=headers)
        assert resp.status_code == 200
        lista = resp.json()
        assert [u["id"] for u in lista] == [1, 2, 3, 4, 5, 6, 7]
        assert all(u["email"] is None for u in lista)


def test_criar_usuario_e_fazer_login(client, admin_headers):
    payload = {
        "nome": "Gabriel Novo",
        "email": "gabriel@teste.com",
        "senha": "NovaSenha#1",
        "perfil": "aluno",
    }
    resp = client.post("/usuarios", json=payload, headers=admin_headers)
    assert resp.status_code == 201
    created = resp.json()
    assert created == {
        "id": 8,
        "nome": "Gabriel Novo",
        "email": "gabriel@teste.com",
        "perfil": "aluno",
    }
    assert "senha" not in created and "senha_hash" not in created

    login_resp = client.post(
        "/auth/login",
        json={"email": "gabriel@teste.com", "senha": "NovaSenha#1"},
    )
    assert login_resp.status_code == 200
    assert login_resp.json()["perfil"] == "aluno"

    # E-mail duplicado -> 409
    dup = client.post("/usuarios", json=payload, headers=admin_headers)
    assert dup.status_code == 409
    assert isinstance(dup.json()["detail"], str)


@pytest.mark.parametrize(
    "override",
    [
        {"nome": "   "},
        {"email": "email_sem_arroba.com"},
        {"senha": "curta12"},
        {"perfil": "coordenador"},
    ],
)
def test_criar_usuario_validacoes_422(client, admin_headers, override):
    payload = {
        "nome": "Teste",
        "email": "novo@teste.com",
        "senha": "SenhaValida#1",
        "perfil": "avaliador",
    }
    payload.update(override)
    assert client.post("/usuarios", json=payload, headers=admin_headers).status_code == 422


def test_nao_admin_nao_cria_nem_edita_usuario(client):
    payload = {
        "nome": "Outro",
        "email": "outro@teste.com",
        "senha": "SenhaValida#1",
        "perfil": "aluno",
    }
    for email in ("aluno1@teste.com", "orient1@teste.com", "aval1@teste.com"):
        headers = auth_headers(client, email)
        assert client.post("/usuarios", json=payload, headers=headers).status_code == 403
        assert client.put("/usuarios/2", json=payload, headers=headers).status_code == 403


def test_editar_usuario_preserva_ou_altera_senha_e_regras_409(
    client, admin_headers, base_entities
):
    # Inexistente -> 404
    r404 = client.put(
        "/usuarios/999",
        json={"nome": "X", "email": "x@teste.com", "perfil": "aluno"},
        headers=admin_headers,
    )
    assert r404.status_code == 404

    # Edita nome mantendo senha (senha omitida e depois senha=None)
    r_edit1 = client.put(
        "/usuarios/3",
        json={"nome": "Bruno Silva", "email": "aluno2@teste.com", "perfil": "aluno"},
        headers=admin_headers,
    )
    assert r_edit1.status_code == 200
    assert r_edit1.json()["nome"] == "Bruno Silva"
    assert client.post("/auth/login", json={"email": "aluno2@teste.com", "senha": "Senha#123"}).status_code == 200

    r_edit2 = client.put(
        "/usuarios/3",
        json={"nome": "Bruno Souza", "email": "aluno2@teste.com", "perfil": "aluno", "senha": None},
        headers=admin_headers,
    )
    assert r_edit2.status_code == 200
    assert client.post("/auth/login", json={"email": "aluno2@teste.com", "senha": "Senha#123"}).status_code == 200

    # Edita alterando senha
    r_pass = client.put(
        "/usuarios/3",
        json={
            "nome": "Bruno Souza",
            "email": "aluno2@teste.com",
            "perfil": "aluno",
            "senha": "NovaSenha#99",
        },
        headers=admin_headers,
    )
    assert r_pass.status_code == 200
    assert client.post("/auth/login", json={"email": "aluno2@teste.com", "senha": "Senha#123"}).status_code == 401
    assert client.post("/auth/login", json={"email": "aluno2@teste.com", "senha": "NovaSenha#99"}).status_code == 200

    # E-mail de outro usuário -> 409
    assert (
        client.put(
            "/usuarios/3",
            json={"nome": "Bruno", "email": "aluno1@teste.com", "perfil": "aluno"},
            headers=admin_headers,
        ).status_code
        == 409
    )

    # Admin não pode mudar o próprio perfil -> 409
    assert (
        client.put(
            "/usuarios/1",
            json={"nome": "Administrador", "email": "admin@teste.com", "perfil": "orientador"},
            headers=admin_headers,
        ).status_code
        == 409
    )

    # Cria apresentação envolvendo aluno 2, orientador 4 e avaliador 6
    apres = client.post(
        "/apresentacoes",
        json={
            "titulo": "TCC Vinculado",
            "aluno_id": 2,
            "orientador_id": 4,
            "disciplina_id": base_entities["disc1"]["id"],
            "avaliadores_ids": [6],
        },
        headers=admin_headers,
    )
    assert apres.status_code == 201

    # Não pode mudar perfil de participante de apresentação (aluno, orientador ou avaliador) -> 409
    assert (
        client.put(
            "/usuarios/2",
            json={"nome": "Ana", "email": "aluno1@teste.com", "perfil": "avaliador"},
            headers=admin_headers,
        ).status_code
        == 409
    )
    assert (
        client.put(
            "/usuarios/4",
            json={"nome": "Carla", "email": "orient1@teste.com", "perfil": "avaliador"},
            headers=admin_headers,
        ).status_code
        == 409
    )
    assert (
        client.put(
            "/usuarios/6",
            json={"nome": "Elisa", "email": "aval1@teste.com", "perfil": "orientador"},
            headers=admin_headers,
        ).status_code
        == 409
    )

    # Usuário sem apresentação pode mudar perfil normalmente -> 200
    r_change = client.put(
        "/usuarios/7",
        json={"nome": "Fábio Orientador", "email": "aval2@teste.com", "perfil": "orientador"},
        headers=admin_headers,
    )
    assert r_change.status_code == 200
    assert r_change.json()["perfil"] == "orientador"
