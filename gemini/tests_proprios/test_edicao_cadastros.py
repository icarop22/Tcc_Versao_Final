"""Testes da Fase 2: edição de disciplinas, salas e apresentações (Etapa 7)."""
from tests_proprios.conftest import auth_headers


def test_editar_disciplina(client, admin_headers, base_entities):
    disc_id = base_entities["disc1"]["id"]

    resp = client.put(
        f"/disciplinas/{disc_id}",
        json={"nome": "TCC I — Atualizada"},
        headers=admin_headers,
    )
    assert resp.status_code == 200
    assert resp.json() == {"id": disc_id, "nome": "TCC I — Atualizada"}

    assert client.put("/disciplinas/9999", json={"nome": "X"}, headers=admin_headers).status_code == 404
    assert client.put(f"/disciplinas/{disc_id}", json={"nome": "   "}, headers=admin_headers).status_code == 422

    aluno_h = auth_headers(client, "aluno1@teste.com")
    assert client.put(f"/disciplinas/{disc_id}", json={"nome": "X"}, headers=aluno_h).status_code == 403


def test_editar_sala_e_restricao_modalidade_agendada(client, admin_headers, base_entities):
    sala_id = base_entities["sala_pres"]["id"]

    # Livre: pode mudar nome e modalidade
    r_livre = client.put(
        f"/salas/{sala_id}",
        json={"nome": "Sala 101 Remota", "modalidade": "remota"},
        headers=admin_headers,
    )
    assert r_livre.status_code == 200
    assert r_livre.json() == {"id": sala_id, "nome": "Sala 101 Remota", "modalidade": "remota"}

    # Volta para presencial e agenda uma apresentação
    client.put(
        f"/salas/{sala_id}",
        json={"nome": "Sala 101", "modalidade": "presencial"},
        headers=admin_headers,
    )
    apres = client.post(
        "/apresentacoes",
        json={
            "titulo": "TCC Sala",
            "aluno_id": 2,
            "orientador_id": 4,
            "disciplina_id": base_entities["disc1"]["id"],
            "avaliadores_ids": [6],
        },
        headers=admin_headers,
    ).json()
    assert (
        client.post(
            f"/apresentacoes/{apres['id']}/agendamento",
            json={
                "inicio": "2026-08-10T10:00:00",
                "fim": "2026-08-10T11:00:00",
                "sala_id": sala_id,
            },
            headers=admin_headers,
        ).status_code
        == 201
    )

    # Mudar modalidade com apresentação agendada -> 409
    assert (
        client.put(
            f"/salas/{sala_id}",
            json={"nome": "Sala 101", "modalidade": "remota"},
            headers=admin_headers,
        ).status_code
        == 409
    )

    # Mudar apenas o nome (mesma modalidade) continua permitido -> 200
    r_nome = client.put(
        f"/salas/{sala_id}",
        json={"nome": "Auditório 101", "modalidade": "presencial"},
        headers=admin_headers,
    )
    assert r_nome.status_code == 200
    assert r_nome.json()["nome"] == "Auditório 101"

    # Após cancelar a apresentação, mudar modalidade volta a ser permitido -> 200
    assert client.delete(f"/apresentacoes/{apres['id']}/agendamento", headers=admin_headers).status_code == 200
    r_mod = client.put(
        f"/salas/{sala_id}",
        json={"nome": "Auditório 101", "modalidade": "remota"},
        headers=admin_headers,
    )
    assert r_mod.status_code == 200
    assert r_mod.json()["modalidade"] == "remota"

    # 404, 422 e 403
    assert (
        client.put(
            "/salas/9999",
            json={"nome": "X", "modalidade": "remota"},
            headers=admin_headers,
        ).status_code
        == 404
    )
    assert (
        client.put(
            f"/salas/{sala_id}",
            json={"nome": "X", "modalidade": "hibrida"},
            headers=admin_headers,
        ).status_code
        == 422
    )
    orient_h = auth_headers(client, "orient1@teste.com")
    assert (
        client.put(
            f"/salas/{sala_id}",
            json={"nome": "X", "modalidade": "remota"},
            headers=orient_h,
        ).status_code
        == 403
    )


def test_editar_apresentacao_estados_e_validacoes(client, admin_headers, base_entities):
    disc1 = base_entities["disc1"]["id"]
    disc2 = base_entities["disc2"]["id"]
    sala = base_entities["sala_pres"]["id"]

    apres = client.post(
        "/apresentacoes",
        json={
            "titulo": "Título Original",
            "aluno_id": 2,
            "orientador_id": 4,
            "disciplina_id": disc1,
            "avaliadores_ids": [6],
        },
        headers=admin_headers,
    ).json()

    # Editar enquanto pendente -> 200 e status continua pendente
    novo_corpo = {
        "titulo": "Título Editado",
        "aluno_id": 3,
        "orientador_id": 5,
        "disciplina_id": disc2,
        "avaliadores_ids": [7, 6],
    }
    r_edit = client.put(f"/apresentacoes/{apres['id']}", json=novo_corpo, headers=admin_headers)
    assert r_edit.status_code == 200
    assert r_edit.json() == {
        "id": apres["id"],
        **novo_corpo,
        "status": "pendente",
        "inicio": None,
        "fim": None,
        "sala_id": None,
    }

    # Agendar -> editar retorna 409
    slot = {"inicio": "2026-08-20T14:00:00", "fim": "2026-08-20T15:00:00", "sala_id": sala}
    assert client.post(f"/apresentacoes/{apres['id']}/agendamento", json=slot, headers=admin_headers).status_code == 201
    assert client.put(f"/apresentacoes/{apres['id']}", json=novo_corpo, headers=admin_headers).status_code == 409

    # Cancelar -> editar volta a ser permitido (200) e status continua cancelada
    assert client.delete(f"/apresentacoes/{apres['id']}/agendamento", headers=admin_headers).status_code == 200
    r_canc_edit = client.put(
        f"/apresentacoes/{apres['id']}",
        json={**novo_corpo, "titulo": "Título Após Cancelamento"},
        headers=admin_headers,
    )
    assert r_canc_edit.status_code == 200
    assert r_canc_edit.json()["status"] == "cancelada"
    assert r_canc_edit.json()["titulo"] == "Título Após Cancelamento"

    # Reagendar e concluir -> editar retorna 409
    assert client.post(f"/apresentacoes/{apres['id']}/agendamento", json=slot, headers=admin_headers).status_code == 201
    assert client.post(f"/apresentacoes/{apres['id']}/concluir", headers=admin_headers).status_code == 200
    assert client.put(f"/apresentacoes/{apres['id']}", json=novo_corpo, headers=admin_headers).status_code == 409

    # 404, 422 e 403
    assert client.put("/apresentacoes/9999", json=novo_corpo, headers=admin_headers).status_code == 404
    apres_pendente = client.post(
        "/apresentacoes",
        json={
            "titulo": "Outra",
            "aluno_id": 2,
            "orientador_id": 4,
            "disciplina_id": disc1,
            "avaliadores_ids": [6],
        },
        headers=admin_headers,
    ).json()
    assert (
        client.put(
            f"/apresentacoes/{apres_pendente['id']}",
            json={**novo_corpo, "avaliadores_ids": [5]},  # igual ao orientador
            headers=admin_headers,
        ).status_code
        == 422
    )
    aluno_h = auth_headers(client, "aluno1@teste.com")
    assert client.put(f"/apresentacoes/{apres_pendente['id']}", json=novo_corpo, headers=aluno_h).status_code == 403
