def _montar(conn, linha) -> dict:
    apresentacao = dict(linha)
    apresentacao["avaliadores_ids"] = [
        l["avaliador_id"]
        for l in conn.execute(
            "SELECT avaliador_id FROM apresentacao_avaliadores "
            "WHERE apresentacao_id = ? ORDER BY posicao",
            (apresentacao["id"],),
        )
    ]
    return apresentacao


def inserir(conn, titulo, aluno_id, orientador_id, disciplina_id, avaliadores_ids) -> int:
    id_ = conn.execute(
        "INSERT INTO apresentacoes (titulo, aluno_id, orientador_id, disciplina_id) "
        "VALUES (?, ?, ?, ?)",
        (titulo, aluno_id, orientador_id, disciplina_id),
    ).lastrowid
    _gravar_banca(conn, id_, avaliadores_ids)
    return id_


def _gravar_banca(conn, id_, avaliadores_ids) -> None:
    conn.executemany(
        "INSERT INTO apresentacao_avaliadores (apresentacao_id, avaliador_id, posicao) "
        "VALUES (?, ?, ?)",
        [(id_, avaliador, posicao) for posicao, avaliador in enumerate(avaliadores_ids)],
    )


def atualizar(conn, id_, titulo, aluno_id, orientador_id, disciplina_id, avaliadores_ids) -> None:
    conn.execute(
        "UPDATE apresentacoes SET titulo = ?, aluno_id = ?, orientador_id = ?, disciplina_id = ? "
        "WHERE id = ?",
        (titulo, aluno_id, orientador_id, disciplina_id, id_),
    )
    conn.execute("DELETE FROM apresentacao_avaliadores WHERE apresentacao_id = ?", (id_,))
    _gravar_banca(conn, id_, avaliadores_ids)


def por_id(conn, id_) -> dict | None:
    linha = conn.execute("SELECT * FROM apresentacoes WHERE id = ?", (id_,)).fetchone()
    return _montar(conn, linha) if linha else None


def agendadas_sobrepostas(conn, inicio, fim, ignorar_id) -> list[dict]:
    """Agendadas cujo intervalo semiaberto [inicio, fim) cruza o informado."""
    linhas = conn.execute(
        "SELECT * FROM apresentacoes "
        "WHERE status = 'agendada' AND id <> ? AND inicio < ? AND fim > ?",
        (ignorar_id, fim, inicio),
    ).fetchall()
    return [_montar(conn, l) for l in linhas]


def atualizar_agendamento(conn, id_, status, inicio, fim, sala_id) -> None:
    conn.execute(
        "UPDATE apresentacoes SET status = ?, inicio = ?, fim = ?, sala_id = ? WHERE id = ?",
        (status, inicio, fim, sala_id, id_),
    )


_E_AVALIADOR = (
    "EXISTS (SELECT 1 FROM apresentacao_avaliadores av "
    "WHERE av.apresentacao_id = a.id AND av.avaliador_id = ?)"
)


def listar(
    conn,
    *,
    do_aluno=None,
    do_orientador=None,
    do_avaliador=None,
    disciplina_id=None,
    aluno_id=None,
    professor_id=None,
    data=None,
    status=None,
) -> list[dict]:
    """Os parâmetros do_* restringem a visibilidade; os demais são filtros. Todos se somam."""
    condicoes = [
        (do_aluno, "a.aluno_id = ?"),
        (do_orientador, "a.orientador_id = ?"),
        (do_avaliador, _E_AVALIADOR),
        (disciplina_id, "a.disciplina_id = ?"),
        (aluno_id, "a.aluno_id = ?"),
        (professor_id, f"(a.orientador_id = ? OR {_E_AVALIADOR})"),
        (data, "substr(a.inicio, 1, 10) = ?"),
        (status, "a.status = ?"),
    ]
    clausulas, parametros = [], []
    for valor, clausula in condicoes:
        if valor is not None:
            clausulas.append(clausula)
            parametros += [valor] * clausula.count("?")
    sql = "SELECT a.* FROM apresentacoes a"
    if clausulas:
        sql += " WHERE " + " AND ".join(clausulas)
    return [_montar(conn, l) for l in conn.execute(sql + " ORDER BY a.id", parametros)]


def usuario_participa(conn, usuario_id) -> bool:
    return bool(
        listar(conn, aluno_id=usuario_id) or listar(conn, professor_id=usuario_id)
    )


def sala_tem_agendada(conn, sala_id) -> bool:
    return conn.execute(
        "SELECT 1 FROM apresentacoes WHERE sala_id = ? AND status = 'agendada' LIMIT 1",
        (sala_id,),
    ).fetchone() is not None
