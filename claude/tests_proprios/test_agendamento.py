import pytest


def test_agendar(cenario):
    a = cenario.criar()
    r = cenario.agendar(a)
    assert r.status_code == 201
    assert r.json()["status"] == "agendada"
    assert r.json()["inicio"] == "2027-03-10T14:00:00"
    assert r.json()["fim"] == "2027-03-10T15:00:00"
    assert r.json()["sala_id"] == 1
    assert cenario.agendar(a, "16:00", "17:00").status_code == 409


# Primeira: aluno 2, orientador 4, avaliador 6, sala 1, 14h-15h.
@pytest.mark.parametrize(
    "aluno,orientador,avaliadores,sala",
    [
        (2, 5, (7,), 2),  # mesmo aluno
        (3, 4, (7,), 2),  # mesmo orientador
        (3, 5, (6,), 2),  # mesmo avaliador
        (3, 5, (4,), 2),  # orientador de uma é avaliador da outra
        (3, 5, (7,), 1),  # mesma sala presencial
    ],
)
def test_conflitos(cenario, aluno, orientador, avaliadores, sala):
    assert cenario.agendar(cenario.criar()).status_code == 201
    outra = cenario.criar(aluno, orientador, avaliadores)
    assert cenario.agendar(outra, "14:30", "15:30", sala).status_code == 409
    assert cenario.obter(outra)["status"] == "pendente"


def test_sala_remota_nao_conflita(cenario):
    assert cenario.agendar(cenario.criar(), sala=3).status_code == 201
    assert cenario.agendar(cenario.criar(3, 5, (7,)), sala=3).status_code == 201


@pytest.mark.parametrize(
    "inicio,fim,esperado",
    [
        ("13:00", "14:00", 201),
        ("15:00", "16:00", 201),
        ("13:00", "14:01", 409),
        ("14:59", "16:00", 409),
        ("14:15", "14:45", 409),
        ("13:00", "16:00", 409),
        ("14:00", "15:00", 409),
    ],
)
def test_limites_do_intervalo(cenario, inicio, fim, esperado):
    assert cenario.agendar(cenario.criar()).status_code == 201
    assert cenario.agendar(cenario.criar(), inicio, fim).status_code == esperado


@pytest.mark.parametrize(
    "corpo",
    [
        {"inicio": "2027-03-10T15:00:00", "fim": "2027-03-10T15:00:00", "sala_id": 1},
        {"inicio": "2027-03-10T15:00:00", "fim": "2027-03-10T14:00:00", "sala_id": 1},
        {"inicio": "2027-03-10 14:00:00", "fim": "2027-03-10T15:00:00", "sala_id": 1},
        {"inicio": "2027-03-10T14:00", "fim": "2027-03-10T15:00:00", "sala_id": 1},
        {"inicio": "2027-03-10T14:00:00Z", "fim": "2027-03-10T15:00:00", "sala_id": 1},
        {"inicio": "2027-02-30T14:00:00", "fim": "2027-03-10T15:00:00", "sala_id": 1},
        {"inicio": "2027-03-10T14:00:00", "fim": "2027-03-10T15:00:00", "sala_id": 99},
        {"inicio": "2027-03-10T14:00:00", "fim": "2027-03-10T15:00:00"},
    ],
)
def test_agendamento_invalido(client, admin, cenario, corpo):
    a = cenario.criar()
    r = client.post(f"/apresentacoes/{a}/agendamento", json=corpo, headers=admin)
    assert r.status_code == 422


def test_apresentacao_inexistente(client, admin, cenario):
    assert cenario.agendar(99).status_code == 404
    assert cenario.agendar(99, metodo="PUT").status_code == 404
    assert client.delete("/apresentacoes/99/agendamento", headers=admin).status_code == 404
    assert client.post("/apresentacoes/99/concluir", headers=admin).status_code == 404


def test_alterar_sem_conflito_consigo_mesma(cenario):
    a = cenario.criar()
    cenario.agendar(a)
    r = cenario.agendar(a, "14:30", "15:30", metodo="PUT")
    assert r.status_code == 200
    assert r.json()["inicio"] == "2027-03-10T14:30:00"


def test_alteracao_com_erro_nao_muda_nada(cenario):
    a, b = cenario.criar(), cenario.criar(3, 5, (7,))
    cenario.agendar(a)
    cenario.agendar(b, "16:00", "17:00", sala=2)
    antes = cenario.obter(b)
    assert cenario.agendar(b, "14:30", "15:30", metodo="PUT").status_code == 409
    assert cenario.agendar(b, "10:00", "11:00", sala=99, metodo="PUT").status_code == 422
    assert cenario.obter(b) == antes


def test_alterar_nao_agendada(cenario):
    assert cenario.agendar(cenario.criar(), metodo="PUT").status_code == 409


def test_cancelar_libera_recursos(client, admin, cenario):
    a, b = cenario.criar(), cenario.criar()
    url = f"/apresentacoes/{a}/agendamento"
    assert client.delete(url, headers=admin).status_code == 409
    cenario.agendar(a)
    r = client.delete(url, headers=admin)
    assert r.status_code == 200
    assert r.json()["status"] == "cancelada"
    assert (r.json()["inicio"], r.json()["fim"], r.json()["sala_id"]) == (None, None, None)
    assert client.delete(url, headers=admin).status_code == 409
    assert cenario.agendar(b).status_code == 201
    assert cenario.agendar(a, "16:00", "17:00").status_code == 201  # pode reagendar


def test_concluir(client, admin, cenario):
    a, b = cenario.criar(), cenario.criar()
    url = f"/apresentacoes/{a}/concluir"
    assert client.post(url, headers=admin).status_code == 409
    cenario.agendar(a)
    r = client.post(url, headers=admin)
    assert r.status_code == 200
    assert r.json()["status"] == "concluida"
    assert client.post(url, headers=admin).status_code == 409
    assert cenario.agendar(a).status_code == 409
    assert cenario.agendar(a, metodo="PUT").status_code == 409
    assert client.delete(f"/apresentacoes/{a}/agendamento", headers=admin).status_code == 409
    assert cenario.agendar(b).status_code == 201  # concluída não bloqueia
