"""Testes de cadastros de disciplinas, salas e apresentações (RF02, RF03, RNF02)."""
import pytest

from tests_proprios.conftest import auth_headers


def test_crud_disciplinas_e_permissoes(client, admin_headers):
    resp = client.post("/disciplinas", json={"nome": "Trabalho de Conclusão I"}, headers=admin_headers)
    assert resp.status_code == 201
    body = resp.json()
    assert body["id"] >= 1
    assert body["nome"] == "Trabalho de Conclusão I"

    aluno_h = auth_headers(client, "aluno1@teste.com")
    orient_h = auth_headers(client, "orient1@teste.com")
    aval_h = auth_headers(client, "aval1@teste.com")

    for h in (aluno_h, orient_h, aval_h):
        assert client.post("/disciplinas", json={"nome": "Outra"}, headers=h).status_code == 403
        lista = client.get("/disciplinas", headers=h)
        assert lista.status_code == 200
        assert len(lista.json()) == 1


def test_disciplina_invalida_retorna_422(client, admin_headers):
    assert client.post("/disciplinas", json={}, headers=admin_headers).status_code == 422
    assert client.post("/disciplinas", json={"nome": "   "}, headers=admin_headers).status_code == 422


def test_salas_presencial_remota_e_validacoes(client, admin_headers):
    r1 = client.post("/salas", json={"nome": "Auditório", "modalidade": "presencial"}, headers=admin_headers)
    r2 = client.post("/salas", json={"nome": "Zoom", "modalidade": "remota"}, headers=admin_headers)
    assert r1.status_code == 201 and r1.json()["modalidade"] == "presencial"
    assert r2.status_code == 201 and r2.json()["modalidade"] == "remota"

    r_inv = client.post("/salas", json={"nome": "Híbrida", "modalidade": "hibrida"}, headers=admin_headers)
    assert r_inv.status_code == 422

    aluno_h = auth_headers(client, "aluno1@teste.com")
    assert client.post("/salas", json={"nome": "S1", "modalidade": "remota"}, headers=aluno_h).status_code == 403
    assert len(client.get("/salas", headers=aluno_h).json()) == 2


def test_criar_apresentacao_valida(client, admin_headers, base_entities):
    payload = {
        "titulo": "Análise de LLMs",
        "aluno_id": 2,
        "orientador_id": 4,
        "disciplina_id": base_entities["disc1"]["id"],
        "avaliadores_ids": [6, 7],
    }
    resp = client.post("/apresentacoes", json=payload, headers=admin_headers)
    assert resp.status_code == 201
    data = resp.json()
    assert data == {
        "id": data["id"],
        "titulo": "Análise de LLMs",
        "aluno_id": 2,
        "orientador_id": 4,
        "disciplina_id": base_entities["disc1"]["id"],
        "avaliadores_ids": [6, 7],
        "status": "pendente",
        "inicio": None,
        "fim": None,
        "sala_id": None,
    }


def test_orientador_pode_atuar_como_avaliador_em_outra_banca(client, admin_headers, base_entities):
    payload = {
        "titulo": "Outro TCC",
        "aluno_id": 2,
        "orientador_id": 4,
        "disciplina_id": base_entities["disc1"]["id"],
        "avaliadores_ids": [5, 6],
    }
    resp = client.post("/apresentacoes", json=payload, headers=admin_headers)
    assert resp.status_code == 201
    assert resp.json()["avaliadores_ids"] == [5, 6]


@pytest.mark.parametrize(
    "override",
    [
        {"titulo": ""},
        {"aluno_id": 999},
        {"aluno_id": 4},  # orientador não é aluno
        {"orientador_id": 999},
        {"orientador_id": 2},  # aluno não é orientador
        {"disciplina_id": 999},
        {"avaliadores_ids": []},
        {"avaliadores_ids": [6, 6]},  # duplicado
        {"avaliadores_ids": [4]},  # mesmo que orientador
        {"avaliadores_ids": [2]},  # aluno não é avaliador
        {"avaliadores_ids": [1]},  # admin não é avaliador
        {"avaliadores_ids": [999]},
        {"aluno_id": "2"},  # strict int
    ],
)
def test_criar_apresentacao_dados_invalidos_retorna_422(client, admin_headers, base_entities, override):
    payload = {
        "titulo": "TCC Teste",
        "aluno_id": 2,
        "orientador_id": 4,
        "disciplina_id": base_entities["disc1"]["id"],
        "avaliadores_ids": [6],
    }
    payload.update(override)
    resp = client.post("/apresentacoes", json=payload, headers=admin_headers)
    assert resp.status_code == 422


def test_nao_admin_nao_cria_apresentacao(client, base_entities):
    payload = {
        "titulo": "TCC",
        "aluno_id": 2,
        "orientador_id": 4,
        "disciplina_id": base_entities["disc1"]["id"],
        "avaliadores_ids": [6],
    }
    for email in ("aluno1@teste.com", "orient1@teste.com", "aval1@teste.com"):
        headers = auth_headers(client, email)
        assert client.post("/apresentacoes", json=payload, headers=headers).status_code == 403
