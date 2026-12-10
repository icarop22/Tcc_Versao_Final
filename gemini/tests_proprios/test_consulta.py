"""Testes de consulta, filtros e visibilidade por perfil (RF06)."""
from tests_proprios.conftest import auth_headers


def _setup_cenario(client, admin_headers, base_entities):
    a1 = client.post(
        "/apresentacoes",
        json={
            "titulo": "TCC Aluno 1",
            "aluno_id": 2,
            "orientador_id": 4,
            "disciplina_id": base_entities["disc1"]["id"],
            "avaliadores_ids": [6],
        },
        headers=admin_headers,
    ).json()
    a2 = client.post(
        "/apresentacoes",
        json={
            "titulo": "TCC Aluno 2",
            "aluno_id": 3,
            "orientador_id": 5,
            "disciplina_id": base_entities["disc2"]["id"],
            "avaliadores_ids": [4, 7],
        },
        headers=admin_headers,
    ).json()

    client.post(
        f"/apresentacoes/{a1['id']}/agendamento",
        json={
            "inicio": "2026-07-01T10:00:00",
            "fim": "2026-07-01T11:00:00",
            "sala_id": base_entities["sala_pres"]["id"],
        },
        headers=admin_headers,
    )
    return a1, a2


def test_visibilidade_por_perfil(client, admin_headers, base_entities):
    a1, a2 = _setup_cenario(client, admin_headers, base_entities)

    # Admin vê todas
    ids_admin = [x["id"] for x in client.get("/apresentacoes", headers=admin_headers).json()]
    assert ids_admin == [a1["id"], a2["id"]]

    # Aluno1 vê apenas a sua (mesmo tentando filtrar por aluno_id=3)
    aluno1_h = auth_headers(client, "aluno1@teste.com")
    assert [x["id"] for x in client.get("/apresentacoes", headers=aluno1_h).json()] == [a1["id"]]
    assert client.get("/apresentacoes?aluno_id=3", headers=aluno1_h).json() == []

    # Orientador1 (id=4) vê apenas as de seus orientandos (a1)
    orient1_h = auth_headers(client, "orient1@teste.com")
    assert [x["id"] for x in client.get("/apresentacoes", headers=orient1_h).json()] == [a1["id"]]

    # Avaliador1 (id=6) vê apenas a1; Avaliador2 (id=7) vê apenas a2
    aval1_h = auth_headers(client, "aval1@teste.com")
    aval2_h = auth_headers(client, "aval2@teste.com")
    assert [x["id"] for x in client.get("/apresentacoes", headers=aval1_h).json()] == [a1["id"]]
    assert [x["id"] for x in client.get("/apresentacoes", headers=aval2_h).json()] == [a2["id"]]


def test_filtros_de_consulta_e_validacao(client, admin_headers, base_entities):
    a1, a2 = _setup_cenario(client, admin_headers, base_entities)

    # Filtro por disciplina
    r_disc = client.get(f"/apresentacoes?disciplina_id={base_entities['disc1']['id']}", headers=admin_headers)
    assert [x["id"] for x in r_disc.json()] == [a1["id"]]

    # Filtro por professor_id=4 encontra tanto como orientador (a1) quanto avaliador (a2)
    r_prof = client.get("/apresentacoes?professor_id=4", headers=admin_headers)
    assert [x["id"] for x in r_prof.json()] == [a1["id"], a2["id"]]

    # Filtro por data e status
    assert [x["id"] for x in client.get("/apresentacoes?data=2026-07-01", headers=admin_headers).json()] == [a1["id"]]
    assert [x["id"] for x in client.get("/apresentacoes?status=pendente", headers=admin_headers).json()] == [a2["id"]]
    assert [x["id"] for x in client.get("/apresentacoes?status=agendada", headers=admin_headers).json()] == [a1["id"]]

    # Filtro inexistente retorna lista vazia; filtro mal formatado retorna 422
    assert client.get("/apresentacoes?disciplina_id=9999", headers=admin_headers).json() == []
    assert client.get("/apresentacoes?data=01-07-2026", headers=admin_headers).status_code == 422
    assert client.get("/apresentacoes?status=invalido", headers=admin_headers).status_code == 422
