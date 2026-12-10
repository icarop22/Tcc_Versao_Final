import sqlite3

import pytest

from app.services.inicializacao import inicializar_banco


def _entrar(client, email, senha="Senha#123"):
    r = client.post("/auth/login", json={"email": email, "senha": senha})
    assert r.status_code == 200, r.text
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


@pytest.fixture
def adm(client):
    return _entrar(client, "admin@teste.com", "Admin#123")


@pytest.fixture
def aluno(client):
    return _entrar(client, "aluno1@teste.com")


def _cenario(client, adm):
    disciplina = client.post("/disciplinas", json={"nome": "TCC II"}, headers=adm).json()["id"]
    sala = client.post("/salas", json={"nome": "S1", "modalidade": "presencial"}, headers=adm).json()["id"]
    corpo = {
        "titulo": "T", "aluno_id": 2, "orientador_id": 4,
        "disciplina_id": disciplina, "avaliadores_ids": [6],
    }
    apresentacao = client.post("/apresentacoes", json=corpo, headers=adm).json()["id"]
    return sala, apresentacao, corpo


def _agendar(client, adm, apresentacao, sala):
    r = client.post(
        f"/apresentacoes/{apresentacao}/agendamento",
        json={"inicio": "2027-01-10T14:00:00", "fim": "2027-01-10T15:00:00", "sala_id": sala},
        headers=adm,
    )
    assert r.status_code == 201, r.text


def test_me(client, aluno):
    assert client.get("/auth/me", headers=aluno).json() == {
        "id": 2, "nome": "Ana Aluna", "email": "aluno1@teste.com", "perfil": "aluno",
    }
    assert client.get("/auth/me").status_code == 401


def test_lista_usuarios_esconde_email_de_nao_admin(client, adm, aluno):
    completa = client.get("/usuarios", headers=adm).json()
    assert [u["id"] for u in completa] == list(range(1, 8))
    assert completa[6] == {"id": 7, "nome": "Fábio Avaliador", "email": "aval2@teste.com", "perfil": "avaliador"}
    assert all(u["email"] is None for u in client.get("/usuarios", headers=aluno).json())


def test_criar_usuario(client, adm, aluno):
    corpo = {"nome": "Gil", "email": "gil@teste.com", "senha": "Segredo#1", "perfil": "aluno"}
    assert client.post("/usuarios", json=corpo, headers=aluno).status_code == 403
    r = client.post("/usuarios", json=corpo, headers=adm)
    assert r.status_code == 201
    assert r.json() == {"id": 8, "nome": "Gil", "email": "gil@teste.com", "perfil": "aluno"}
    assert client.post("/usuarios", json=corpo, headers=adm).status_code == 409
    _entrar(client, "gil@teste.com", "Segredo#1")


@pytest.mark.parametrize("campo,valor", [("perfil", "x"), ("email", "semarroba"), ("senha", "curta"), ("nome", " ")])
def test_criar_usuario_invalido(client, adm, campo, valor):
    corpo = {"nome": "Gil", "email": "gil@teste.com", "senha": "Segredo#1", "perfil": "aluno", campo: valor}
    assert client.post("/usuarios", json=corpo, headers=adm).status_code == 422


def test_editar_usuario(client, adm):
    corpo = {"nome": "Ana B", "email": "aluno1@teste.com", "perfil": "aluno"}
    assert client.put("/usuarios/2", json=corpo, headers=adm).json()["nome"] == "Ana B"
    _entrar(client, "aluno1@teste.com")  # senha mantida
    assert client.put("/usuarios/2", json={**corpo, "senha": "Outra#123"}, headers=adm).status_code == 200
    _entrar(client, "aluno1@teste.com", "Outra#123")
    assert client.put("/usuarios/2", json={**corpo, "email": "admin@teste.com"}, headers=adm).status_code == 409
    assert client.put("/usuarios/99", json=corpo, headers=adm).status_code == 404


def test_perfil_travado(client, adm):
    _cenario(client, adm)
    for id_, email in ((2, "aluno1@teste.com"), (4, "orient1@teste.com"), (6, "aval1@teste.com")):
        corpo = {"nome": "N", "email": email, "perfil": "admin"}
        assert client.put(f"/usuarios/{id_}", json=corpo, headers=adm).status_code == 409
    eu = {"nome": "Adm", "email": "admin@teste.com", "perfil": "aluno"}
    assert client.put("/usuarios/1", json=eu, headers=adm).status_code == 409


def test_editar_disciplina_e_sala(client, adm, aluno):
    sala, apresentacao, _ = _cenario(client, adm)
    assert client.put("/disciplinas/1", json={"nome": "Nova"}, headers=adm).json() == {"id": 1, "nome": "Nova"}
    assert client.put("/disciplinas/9", json={"nome": "N"}, headers=adm).status_code == 404
    assert client.put("/disciplinas/1", json={"nome": "N"}, headers=aluno).status_code == 403
    remota = {"nome": "S1", "modalidade": "remota"}
    assert client.put(f"/salas/{sala}", json=remota, headers=adm).status_code == 200
    assert client.put("/salas/9", json=remota, headers=adm).status_code == 404
    _agendar(client, adm, apresentacao, sala)
    assert client.put(f"/salas/{sala}", json={**remota, "modalidade": "presencial"}, headers=adm).status_code == 409
    assert client.put(f"/salas/{sala}", json={**remota, "nome": "S2"}, headers=adm).status_code == 200


def test_editar_apresentacao(client, adm):
    sala, apresentacao, corpo = _cenario(client, adm)
    r = client.put(f"/apresentacoes/{apresentacao}", json={**corpo, "titulo": "U", "avaliadores_ids": [7, 6]}, headers=adm)
    assert r.status_code == 200
    assert (r.json()["titulo"], r.json()["avaliadores_ids"], r.json()["status"]) == ("U", [7, 6], "pendente")
    assert client.put(f"/apresentacoes/{apresentacao}", json={**corpo, "aluno_id": 4}, headers=adm).status_code == 422
    assert client.put("/apresentacoes/99", json=corpo, headers=adm).status_code == 404
    _agendar(client, adm, apresentacao, sala)
    assert client.put(f"/apresentacoes/{apresentacao}", json=corpo, headers=adm).status_code == 409


def test_migra_banco_da_fase_1(tmp_path, monkeypatch):
    banco = tmp_path / "velho.db"
    conn = sqlite3.connect(banco)
    conn.execute("CREATE TABLE usuarios (id INTEGER PRIMARY KEY, email TEXT NOT NULL UNIQUE, senha_hash TEXT NOT NULL, perfil TEXT NOT NULL)")
    conn.execute("INSERT INTO usuarios VALUES (2, 'aluno1@teste.com', 'a$b', 'aluno')")
    conn.execute("INSERT INTO usuarios VALUES (9, 'x@teste.com', 'a$b', 'aluno')")
    conn.commit()
    conn.close()
    monkeypatch.setenv("TCC_DB", str(banco))
    inicializar_banco()
    inicializar_banco()
    conn = sqlite3.connect(banco)
    assert conn.execute("SELECT nome FROM usuarios ORDER BY id").fetchall() == [("Ana Aluna",), ("x@teste.com",)]
    conn.close()
