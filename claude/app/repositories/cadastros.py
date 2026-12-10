"""Disciplinas e salas."""


def inserir_disciplina(conn, nome) -> int:
    return conn.execute("INSERT INTO disciplinas (nome) VALUES (?)", (nome,)).lastrowid


def listar_disciplinas(conn) -> list[dict]:
    return [dict(l) for l in conn.execute("SELECT id, nome FROM disciplinas ORDER BY id")]


def disciplina_por_id(conn, id_):
    return conn.execute("SELECT * FROM disciplinas WHERE id = ?", (id_,)).fetchone()


def inserir_sala(conn, nome, modalidade) -> int:
    return conn.execute(
        "INSERT INTO salas (nome, modalidade) VALUES (?, ?)", (nome, modalidade)
    ).lastrowid


def listar_salas(conn) -> list[dict]:
    return [dict(l) for l in conn.execute("SELECT id, nome, modalidade FROM salas ORDER BY id")]


def sala_por_id(conn, id_):
    return conn.execute("SELECT * FROM salas WHERE id = ?", (id_,)).fetchone()


def atualizar_disciplina(conn, id_, nome) -> None:
    conn.execute("UPDATE disciplinas SET nome = ? WHERE id = ?", (nome, id_))


def atualizar_sala(conn, id_, nome, modalidade) -> None:
    conn.execute("UPDATE salas SET nome = ?, modalidade = ? WHERE id = ?", (nome, modalidade, id_))
