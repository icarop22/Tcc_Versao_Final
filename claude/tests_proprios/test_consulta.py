import pytest


@pytest.fixture
def dados(client, admin, cenario):
    """1: aluno 2, orient 4, aval 6, agendada. 2: aluno 3, orient 5, avals 7 e 4, pendente."""
    client.post("/disciplinas", json={"nome": "TCC II"}, headers=admin)
    cenario.agendar(cenario.criar(2, 4, (6,)))
    cenario.criar(3, 5, (7, 4))


def _ids(client, headers, **params):
    r = client.get("/apresentacoes", params=params, headers=headers)
    assert r.status_code == 200, r.text
    return [a["id"] for a in r.json()]


@pytest.mark.parametrize(
    "email,esperado",
    [
        ("aluno1@teste.com", [1]),
        ("aluno2@teste.com", [2]),
        ("orient1@teste.com", [1]),  # orientador vê apenas os seus orientandos
        ("orient2@teste.com", [2]),
        ("aval1@teste.com", [1]),
        ("aval2@teste.com", [2]),
    ],
)
def test_visibilidade(client, entrar, dados, email, esperado):
    assert _ids(client, entrar(email)) == esperado


@pytest.mark.parametrize(
    "params,esperado",
    [
        ({}, [1, 2]),
        ({"disciplina_id": 1}, [1, 2]),
        ({"disciplina_id": 2}, []),
        ({"aluno_id": 3}, [2]),
        ({"professor_id": 4}, [1, 2]),
        ({"professor_id": 6}, [1]),
        ({"data": "2027-03-10"}, [1]),
        ({"data": "2027-03-11"}, []),
        ({"status": "pendente"}, [2]),
        ({"status": "agendada", "professor_id": 4}, [1]),
    ],
)
def test_filtros(client, admin, dados, params, esperado):
    assert _ids(client, admin, **params) == esperado


def test_filtro_nao_amplia_visibilidade(client, entrar, dados):
    assert _ids(client, entrar("aluno1@teste.com"), aluno_id=3) == []


@pytest.mark.parametrize(
    "params",
    [{"data": "10/03/2027"}, {"data": "2027-13-01"}, {"status": "outro"}, {"aluno_id": "abc"}],
)
def test_filtro_invalido(client, admin, params):
    assert client.get("/apresentacoes", params=params, headers=admin).status_code == 422
