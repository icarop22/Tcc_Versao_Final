import uuid

from conftest import IDS, agendar, login, nova_ap, nova_sala


# ---- RF01 / RNF01: autenticação e acesso
def test_login_valido(c):
    r = c.post("/auth/login", json={"email": "admin@teste.com", "senha": "Admin#123"})
    assert r.status_code == 200
    j = r.json()
    assert j["access_token"] and j["token_type"].lower() == "bearer" and j["perfil"] == "admin"


def test_login_senha_incorreta(c):
    r = c.post("/auth/login", json={"email": "admin@teste.com", "senha": "errada"})
    assert r.status_code == 401


def test_sem_token(c):
    assert c.get("/disciplinas").status_code == 401


def test_logout_invalida_token(c):
    h = login(c, "aluno2")
    assert c.post("/auth/logout", headers=h).status_code == 204
    assert c.get("/disciplinas", headers=h).status_code == 401


def test_aluno_nao_cria_disciplina(c, h):
    r = c.post("/disciplinas", json={"nome": "X"}, headers=h["aluno1"])
    assert r.status_code == 403


# ---- RF02: disciplinas e salas
def test_admin_cria_disciplina(c, h):
    nome = f"D-{uuid.uuid4().hex[:6]}"
    r = c.post("/disciplinas", json={"nome": nome}, headers=h["admin"])
    assert r.status_code == 201 and r.json()["nome"] == nome
    assert nome in [d["nome"] for d in c.get("/disciplinas", headers=h["aluno1"]).json()]


def test_sala_modalidade_invalida(c, h):
    r = c.post("/salas", json={"nome": "Z", "modalidade": "hibrida"}, headers=h["admin"])
    assert r.status_code == 422


def test_sala_valida(c, h):
    r = c.post("/salas", json={"nome": f"S-{uuid.uuid4().hex[:6]}", "modalidade": "remota"}, headers=h["admin"])
    assert r.status_code == 201 and r.json()["modalidade"] == "remota"


# ---- RF03: apresentações
def test_apresentacao_pendente(c, h, disc):
    ap = nova_ap(c, h, disc)
    assert ap["status"] == "pendente" and ap["inicio"] is None and ap["sala_id"] is None


def test_apresentacao_sem_titulo(c, h, disc):
    corpo = {"aluno_id": 2, "orientador_id": 4, "disciplina_id": disc, "avaliadores_ids": [6]}
    assert c.post("/apresentacoes", json=corpo, headers=h["admin"]).status_code == 422


def test_apresentacao_referencia_inexistente(c, h, disc):
    corpo = {"titulo": "T", "aluno_id": 99999, "orientador_id": 4, "disciplina_id": disc, "avaliadores_ids": [6]}
    assert c.post("/apresentacoes", json=corpo, headers=h["admin"]).status_code == 422


# ---- RF04: agendamento
def test_agendamento_valido(c, h, disc, dia):
    ap = nova_ap(c, h, disc)
    r = agendar(c, h, ap["id"], dia, "14:00", "15:00", nova_sala(c, h))
    assert r.status_code == 201
    assert r.json()["status"] == "agendada" and r.json()["inicio"].startswith(f"{dia}T14:00")


def test_fim_antes_do_inicio(c, h, disc, dia):
    ap = nova_ap(c, h, disc)
    assert agendar(c, h, ap["id"], dia, "15:00", "14:00", nova_sala(c, h)).status_code == 422
    assert agendar(c, h, ap["id"], dia, "15:00", "15:00", nova_sala(c, h)).status_code == 422


def test_aluno_nao_agenda(c, h, disc, dia):
    ap = nova_ap(c, h, disc)
    assert agendar(c, h, ap["id"], dia, "14:00", "15:00", nova_sala(c, h), quem="aluno1").status_code == 403


def test_agendar_duas_vezes(c, h, disc, dia):
    ap = nova_ap(c, h, disc)
    sala = nova_sala(c, h)
    assert agendar(c, h, ap["id"], dia, "14:00", "15:00", sala).status_code == 201
    assert agendar(c, h, ap["id"], dia, "16:00", "17:00", sala).status_code == 409


# ---- RF05: conflitos
def _base(c, h, disc, dia):
    a = nova_ap(c, h, disc, "aluno1", "orient1", ("aval1",))
    sala = nova_sala(c, h)
    assert agendar(c, h, a["id"], dia, "14:00", "15:00", sala).status_code == 201
    return a, sala


def test_conflito_aluno(c, h, disc, dia):
    _base(c, h, disc, dia)
    b = nova_ap(c, h, disc, "aluno1", "orient2", ("aval2",))
    assert agendar(c, h, b["id"], dia, "14:30", "15:30", nova_sala(c, h)).status_code == 409


def test_conflito_orientador(c, h, disc, dia):
    _base(c, h, disc, dia)
    b = nova_ap(c, h, disc, "aluno2", "orient1", ("aval2",))
    assert agendar(c, h, b["id"], dia, "14:30", "15:30", nova_sala(c, h)).status_code == 409


def test_conflito_avaliador(c, h, disc, dia):
    _base(c, h, disc, dia)
    b = nova_ap(c, h, disc, "aluno2", "orient2", ("aval1",))
    assert agendar(c, h, b["id"], dia, "14:30", "15:30", nova_sala(c, h)).status_code == 409


def test_conflito_professor_em_papeis_diferentes(c, h, disc, dia):
    _base(c, h, disc, dia)  # orient1 é orientador aqui
    b = nova_ap(c, h, disc, "aluno2", "orient2", ("orient1",))  # e avaliador na outra
    assert agendar(c, h, b["id"], dia, "14:00", "15:00", nova_sala(c, h)).status_code == 409


def test_conflito_sala_presencial(c, h, disc, dia):
    _, sala = _base(c, h, disc, dia)
    b = nova_ap(c, h, disc, "aluno2", "orient2", ("aval2",))
    assert agendar(c, h, b["id"], dia, "14:30", "15:30", sala).status_code == 409


def test_sala_remota_nao_conflita(c, h, disc, dia):
    remota = nova_sala(c, h, "remota")
    a = nova_ap(c, h, disc, "aluno1", "orient1", ("aval1",))
    b = nova_ap(c, h, disc, "aluno2", "orient2", ("aval2",))
    assert agendar(c, h, a["id"], dia, "14:00", "15:00", remota).status_code == 201
    assert agendar(c, h, b["id"], dia, "14:00", "15:00", remota).status_code == 201


def test_horario_limitrofe_nao_conflita(c, h, disc, dia):
    _, sala = _base(c, h, disc, dia)
    b = nova_ap(c, h, disc, "aluno2", "orient2", ("aval2",))
    assert agendar(c, h, b["id"], dia, "15:00", "16:00", sala).status_code == 201


def test_alteracao_com_conflito_nao_altera(c, h, disc, dia):
    _, sala = _base(c, h, disc, dia)
    b = nova_ap(c, h, disc, "aluno2", "orient2", ("aval2",))
    assert agendar(c, h, b["id"], dia, "16:00", "17:00", sala).status_code == 201
    r = agendar(c, h, b["id"], dia, "14:30", "15:30", sala, metodo="PUT")
    assert r.status_code == 409
    atual = [x for x in c.get("/apresentacoes", headers=h["admin"]).json() if x["id"] == b["id"]][0]
    assert atual["inicio"].startswith(f"{dia}T16:00")


def test_alteracao_sem_autoconflito(c, h, disc, dia):
    a, sala = _base(c, h, disc, dia)
    r = agendar(c, h, a["id"], dia, "14:30", "15:30", sala, metodo="PUT")
    assert r.status_code == 200 and r.json()["inicio"].startswith(f"{dia}T14:30")


def test_alterar_sem_agendamento(c, h, disc, dia):
    a = nova_ap(c, h, disc)
    assert agendar(c, h, a["id"], dia, "14:00", "15:00", nova_sala(c, h), metodo="PUT").status_code == 409


def test_cancelamento_libera_recursos(c, h, disc, dia):
    a, sala = _base(c, h, disc, dia)
    r = c.delete(f"/apresentacoes/{a['id']}/agendamento", headers=h["admin"])
    assert r.status_code == 200 and r.json()["status"] == "cancelada"
    b = nova_ap(c, h, disc, "aluno1", "orient1", ("aval1",))
    assert agendar(c, h, b["id"], dia, "14:00", "15:00", sala).status_code == 201


def test_concluir(c, h, disc, dia):
    a, _ = _base(c, h, disc, dia)
    assert c.post(f"/apresentacoes/{a['id']}/concluir", headers=h["aluno1"]).status_code == 403
    r = c.post(f"/apresentacoes/{a['id']}/concluir", headers=h["admin"])
    assert r.status_code == 200 and r.json()["status"] == "concluida"
    p = nova_ap(c, h, disc)
    assert c.post(f"/apresentacoes/{p['id']}/concluir", headers=h["admin"]).status_code == 409


# ---- RF06: consulta e visibilidade
def test_filtros(c, h, disc, dia):
    a, _ = _base(c, h, disc, dia)
    p = nova_ap(c, h, disc, "aluno2", "orient2", ("aval2",))
    r = c.get("/apresentacoes", params={"disciplina_id": disc, "status": "agendada"}, headers=h["admin"])
    ids = [x["id"] for x in r.json()]
    assert a["id"] in ids and p["id"] not in ids
    r = c.get("/apresentacoes", params={"data": dia, "aluno_id": IDS["aluno1"]}, headers=h["admin"])
    assert a["id"] in [x["id"] for x in r.json()]
    r = c.get("/apresentacoes", params={"professor_id": IDS["aval2"], "disciplina_id": disc}, headers=h["admin"])
    assert [x["id"] for x in r.json()] == [p["id"]]


def test_visibilidade_por_perfil(c, h, disc):
    a = nova_ap(c, h, disc, "aluno1", "orient1", ("aval1",))
    ver = lambda quem: [x["id"] for x in c.get("/apresentacoes", headers=h[quem]).json()]
    assert a["id"] in ver("aluno1") and a["id"] in ver("orient1") and a["id"] in ver("aval1")
    assert a["id"] not in ver("aluno2") and a["id"] not in ver("orient2") and a["id"] not in ver("aval2")
    assert a["id"] in ver("admin")
