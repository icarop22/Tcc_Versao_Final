"""Testes de agendamento, detecção de conflitos e ciclo de vida (RF04, RF05)."""
import pytest

from tests_proprios.conftest import auth_headers


def _nova_apresentacao(client, admin_headers, disc_id, aluno=2, orientador=4, avaliadores=None, titulo="TCC"):
    resp = client.post(
        "/apresentacoes",
        json={
            "titulo": titulo,
            "aluno_id": aluno,
            "orientador_id": orientador,
            "disciplina_id": disc_id,
            "avaliadores_ids": avaliadores or [6],
        },
        headers=admin_headers,
    )
    assert resp.status_code == 201
    return resp.json()


def test_agendamento_valido_e_limitrofe_sem_conflito(client, admin_headers, base_entities):
    a1 = _nova_apresentacao(client, admin_headers, base_entities["disc1"]["id"])
    a2 = _nova_apresentacao(client, admin_headers, base_entities["disc1"]["id"])

    r1 = client.post(
        f"/apresentacoes/{a1['id']}/agendamento",
        json={
            "inicio": "2026-06-10T14:00:00",
            "fim": "2026-06-10T15:00:00",
            "sala_id": base_entities["sala_pres"]["id"],
        },
        headers=admin_headers,
    )
    assert r1.status_code == 201
    assert r1.json()["status"] == "agendada"

    # Horário limítrofe [15:00, 16:00) com mesmos participantes e mesma sala NÃO conflita
    r2 = client.post(
        f"/apresentacoes/{a2['id']}/agendamento",
        json={
            "inicio": "2026-06-10T15:00:00",
            "fim": "2026-06-10T16:00:00",
            "sala_id": base_entities["sala_pres"]["id"],
        },
        headers=admin_headers,
    )
    assert r2.status_code == 201
    assert r2.json()["status"] == "agendada"


def test_conflitos_aluno_orientador_avaliador_papel_cruzado_e_sala(client, admin_headers, base_entities):
    disc = base_entities["disc1"]["id"]
    sala1 = base_entities["sala_pres"]["id"]
    sala2 = base_entities["sala_pres2"]["id"]

    # Base: aluno=2, orientador=4, avaliador=[6], sala1, 10:00-11:00
    base = _nova_apresentacao(client, admin_headers, disc, aluno=2, orientador=4, avaliadores=[6])
    assert (
        client.post(
            f"/apresentacoes/{base['id']}/agendamento",
            json={"inicio": "2026-06-11T10:00:00", "fim": "2026-06-11T11:00:00", "sala_id": sala1},
            headers=admin_headers,
        ).status_code
        == 201
    )

    casos_conflito = [
        # Mesmo aluno (2)
        _nova_apresentacao(client, admin_headers, disc, aluno=2, orientador=5, avaliadores=[7]),
        # Mesmo orientador (4)
        _nova_apresentacao(client, admin_headers, disc, aluno=3, orientador=4, avaliadores=[7]),
        # Mesmo avaliador (6)
        _nova_apresentacao(client, admin_headers, disc, aluno=3, orientador=5, avaliadores=[6]),
        # Papel cruzado: orientador (4) na base atuando como avaliador aqui
        _nova_apresentacao(client, admin_headers, disc, aluno=3, orientador=5, avaliadores=[4]),
    ]
    for apres in casos_conflito:
        resp = client.post(
            f"/apresentacoes/{apres['id']}/agendamento",
            json={"inicio": "2026-06-11T10:30:00", "fim": "2026-06-11T11:30:00", "sala_id": sala2},
            headers=admin_headers,
        )
        assert resp.status_code == 409

    # Conflito somente de sala presencial (participantes distintos)
    distinta = _nova_apresentacao(client, admin_headers, disc, aluno=3, orientador=5, avaliadores=[7])
    resp_sala = client.post(
        f"/apresentacoes/{distinta['id']}/agendamento",
        json={"inicio": "2026-06-11T10:15:00", "fim": "2026-06-11T10:45:00", "sala_id": sala1},
        headers=admin_headers,
    )
    assert resp_sala.status_code == 409


def test_sala_remota_nao_gera_conflito_de_sala(client, admin_headers, base_entities):
    disc = base_entities["disc1"]["id"]
    sala_rem = base_entities["sala_rem"]["id"]

    a1 = _nova_apresentacao(client, admin_headers, disc, aluno=2, orientador=4, avaliadores=[6])
    a2 = _nova_apresentacao(client, admin_headers, disc, aluno=3, orientador=5, avaliadores=[7])

    r1 = client.post(
        f"/apresentacoes/{a1['id']}/agendamento",
        json={"inicio": "2026-06-12T09:00:00", "fim": "2026-06-12T10:00:00", "sala_id": sala_rem},
        headers=admin_headers,
    )
    r2 = client.post(
        f"/apresentacoes/{a2['id']}/agendamento",
        json={"inicio": "2026-06-12T09:00:00", "fim": "2026-06-12T10:00:00", "sala_id": sala_rem},
        headers=admin_headers,
    )
    assert r1.status_code == 201
    assert r2.status_code == 201


def test_alteracao_sem_autoconflito_e_rollback_em_conflito(client, admin_headers, base_entities):
    disc = base_entities["disc1"]["id"]
    sala = base_entities["sala_pres"]["id"]

    a1 = _nova_apresentacao(client, admin_headers, disc, aluno=2, orientador=4, avaliadores=[6])
    a2 = _nova_apresentacao(client, admin_headers, disc, aluno=3, orientador=5, avaliadores=[7])

    client.post(
        f"/apresentacoes/{a1['id']}/agendamento",
        json={"inicio": "2026-06-15T14:00:00", "fim": "2026-06-15T15:00:00", "sala_id": sala},
        headers=admin_headers,
    )
    client.post(
        f"/apresentacoes/{a2['id']}/agendamento",
        json={"inicio": "2026-06-15T16:00:00", "fim": "2026-06-15T17:00:00", "sala_id": sala},
        headers=admin_headers,
    )

    # Remarcar a1 sobrepondo o próprio intervalo anterior (sem auto-conflito)
    r_ok = client.put(
        f"/apresentacoes/{a1['id']}/agendamento",
        json={"inicio": "2026-06-15T14:30:00", "fim": "2026-06-15T15:30:00", "sala_id": sala},
        headers=admin_headers,
    )
    assert r_ok.status_code == 200
    assert r_ok.json()["inicio"] == "2026-06-15T14:30:00"

    # Tentar mover a1 para cima de a2 -> 409 e nada muda
    r_conf = client.put(
        f"/apresentacoes/{a1['id']}/agendamento",
        json={"inicio": "2026-06-15T16:30:00", "fim": "2026-06-15T17:30:00", "sala_id": sala},
        headers=admin_headers,
    )
    assert r_conf.status_code == 409
    lista = client.get("/apresentacoes", headers=admin_headers).json()
    atual = next(item for item in lista if item["id"] == a1["id"])
    assert atual["inicio"] == "2026-06-15T14:30:00"
    assert atual["fim"] == "2026-06-15T15:30:00"


def test_cancelamento_libera_recursos_e_conclusao_mantem_historico(client, admin_headers, base_entities):
    disc = base_entities["disc1"]["id"]
    sala = base_entities["sala_pres"]["id"]

    a1 = _nova_apresentacao(client, admin_headers, disc, aluno=2, orientador=4, avaliadores=[6])
    a2 = _nova_apresentacao(client, admin_headers, disc, aluno=2, orientador=4, avaliadores=[6])

    slot = {"inicio": "2026-06-20T09:00:00", "fim": "2026-06-20T10:00:00", "sala_id": sala}
    assert client.post(f"/apresentacoes/{a1['id']}/agendamento", json=slot, headers=admin_headers).status_code == 201

    # Cancelar a1 libera recursos e limpa campos
    r_canc = client.delete(f"/apresentacoes/{a1['id']}/agendamento", headers=admin_headers)
    assert r_canc.status_code == 200
    assert r_canc.json()["status"] == "cancelada"
    assert r_canc.json()["inicio"] is None
    assert r_canc.json()["fim"] is None
    assert r_canc.json()["sala_id"] is None

    # Agora a2 pode ocupar o mesmo horário/sala/participantes
    assert client.post(f"/apresentacoes/{a2['id']}/agendamento", json=slot, headers=admin_headers).status_code == 201

    # Concluir a2 mantém histórico e libera recursos para reagendar a1
    r_conc = client.post(f"/apresentacoes/{a2['id']}/concluir", headers=admin_headers)
    assert r_conc.status_code == 200
    assert r_conc.json()["status"] == "concluida"
    assert r_conc.json()["inicio"] == slot["inicio"]
    assert r_conc.json()["sala_id"] == sala

    assert client.post(f"/apresentacoes/{a1['id']}/agendamento", json=slot, headers=admin_headers).status_code == 201


def test_erros_validacao_estado_404_e_permissoes(client, admin_headers, base_entities):
    disc = base_entities["disc1"]["id"]
    sala = base_entities["sala_pres"]["id"]
    a1 = _nova_apresentacao(client, admin_headers, disc)

    # fim <= inicio e formatos inválidos -> 422
    for payload in [
        {"inicio": "2026-06-20T10:00:00", "fim": "2026-06-20T10:00:00", "sala_id": sala},
        {"inicio": "2026-06-20T11:00:00", "fim": "2026-06-20T10:00:00", "sala_id": sala},
        {"inicio": "2026-02-30T10:00:00", "fim": "2026-03-01T10:00:00", "sala_id": sala},
        {"inicio": "2026-06-20 10:00:00", "fim": "2026-06-20T11:00:00", "sala_id": sala},
        {"inicio": "2026-06-20T10:00:00", "fim": "2026-06-20T11:00:00", "sala_id": 9999},
    ]:
        assert client.post(f"/apresentacoes/{a1['id']}/agendamento", json=payload, headers=admin_headers).status_code == 422

    # Estados inválidos em pendente -> 409
    valid_slot = {"inicio": "2026-06-20T10:00:00", "fim": "2026-06-20T11:00:00", "sala_id": sala}
    assert client.put(f"/apresentacoes/{a1['id']}/agendamento", json=valid_slot, headers=admin_headers).status_code == 409
    assert client.delete(f"/apresentacoes/{a1['id']}/agendamento", headers=admin_headers).status_code == 409
    assert client.post(f"/apresentacoes/{a1['id']}/concluir", headers=admin_headers).status_code == 409

    # Inexistente -> 404
    assert client.post("/apresentacoes/9999/agendamento", json=valid_slot, headers=admin_headers).status_code == 404
    assert client.put("/apresentacoes/9999/agendamento", json=valid_slot, headers=admin_headers).status_code == 404
    assert client.delete("/apresentacoes/9999/agendamento", headers=admin_headers).status_code == 404
    assert client.post("/apresentacoes/9999/concluir", headers=admin_headers).status_code == 404

    # Agendar duas vezes -> 409
    assert client.post(f"/apresentacoes/{a1['id']}/agendamento", json=valid_slot, headers=admin_headers).status_code == 201
    assert client.post(f"/apresentacoes/{a1['id']}/agendamento", json=valid_slot, headers=admin_headers).status_code == 409

    # Não admin -> 403
    aluno_h = auth_headers(client, "aluno1@teste.com")
    assert client.post(f"/apresentacoes/{a1['id']}/agendamento", json=valid_slot, headers=aluno_h).status_code == 403
    assert client.put(f"/apresentacoes/{a1['id']}/agendamento", json=valid_slot, headers=aluno_h).status_code == 403
    assert client.delete(f"/apresentacoes/{a1['id']}/agendamento", headers=aluno_h).status_code == 403
    assert client.post(f"/apresentacoes/{a1['id']}/concluir", headers=aluno_h).status_code == 403
