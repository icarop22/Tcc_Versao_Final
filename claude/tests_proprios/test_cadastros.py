import pytest

APRESENTACAO = {
    "titulo": "T",
    "aluno_id": 2,
    "orientador_id": 4,
    "disciplina_id": 1,
    "avaliadores_ids": [6, 7],
}


def test_disciplinas_e_salas(client, admin, entrar):
    r = client.post("/disciplinas", json={"nome": "TCC"}, headers=admin)
    assert (r.status_code, r.json()) == (201, {"id": 1, "nome": "TCC"})
    r = client.post("/salas", json={"nome": "S", "modalidade": "remota"}, headers=admin)
    assert (r.status_code, r.json()) == (201, {"id": 1, "nome": "S", "modalidade": "remota"})
    aluno = entrar("aluno1@teste.com")
    assert client.get("/disciplinas", headers=aluno).json() == [{"id": 1, "nome": "TCC"}]
    assert len(client.get("/salas", headers=aluno).json()) == 1


@pytest.mark.parametrize(
    "caminho,corpo",
    [
        ("/disciplinas", {}),
        ("/disciplinas", {"nome": "   "}),
        ("/salas", {"nome": "S"}),
        ("/salas", {"nome": "S", "modalidade": "hibrida"}),
    ],
)
def test_cadastro_invalido(client, admin, caminho, corpo):
    assert client.post(caminho, json=corpo, headers=admin).status_code == 422


@pytest.mark.parametrize("email", ["aluno1@teste.com", "orient1@teste.com", "aval1@teste.com"])
def test_escrita_somente_admin(client, entrar, email):
    h = entrar(email)
    corpo_ag = {"inicio": "2027-01-01T10:00:00", "fim": "2027-01-01T11:00:00", "sala_id": 1}
    pedidos = [
        ("POST", "/disciplinas", {"nome": "x"}),
        ("POST", "/salas", {"nome": "x", "modalidade": "remota"}),
        ("POST", "/apresentacoes", APRESENTACAO),
        ("POST", "/apresentacoes/1/agendamento", corpo_ag),
        ("PUT", "/apresentacoes/1/agendamento", corpo_ag),
        ("DELETE", "/apresentacoes/1/agendamento", None),
        ("POST", "/apresentacoes/1/concluir", None),
    ]
    for metodo, caminho, corpo in pedidos:
        assert client.request(metodo, caminho, json=corpo, headers=h).status_code == 403, caminho
        assert client.request(metodo, caminho, json=corpo).status_code == 401, caminho


def test_criar_apresentacao(client, admin, cenario):
    r = client.post("/apresentacoes", json=APRESENTACAO, headers=admin)
    assert r.status_code == 201
    assert r.json() == {**APRESENTACAO, "id": 1, "status": "pendente", "inicio": None, "fim": None, "sala_id": None}


@pytest.mark.parametrize(
    "mudanca",
    [
        {"titulo": ""},
        {"aluno_id": 99},
        {"aluno_id": 4},
        {"aluno_id": "2"},
        {"aluno_id": 10**30},
        {"orientador_id": 6},
        {"disciplina_id": 99},
        {"avaliadores_ids": []},
        {"avaliadores_ids": [99]},
        {"avaliadores_ids": [2]},
        {"avaliadores_ids": [6, 6]},
        {"avaliadores_ids": [4]},
    ],
)
def test_apresentacao_invalida(client, admin, cenario, mudanca):
    r = client.post("/apresentacoes", json={**APRESENTACAO, **mudanca}, headers=admin)
    assert r.status_code == 422


@pytest.mark.parametrize("campo", list(APRESENTACAO))
def test_apresentacao_campo_ausente(client, admin, cenario, campo):
    corpo = {k: v for k, v in APRESENTACAO.items() if k != campo}
    assert client.post("/apresentacoes", json=corpo, headers=admin).status_code == 422
