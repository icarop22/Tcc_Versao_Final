def inserir(conn, token_hash, usuario_id, expira_em) -> None:
    conn.execute(
        "INSERT INTO tokens (token_hash, usuario_id, expira_em) VALUES (?, ?, ?)",
        (token_hash, usuario_id, expira_em),
    )


def usuario_do_token(conn, token_hash, agora):
    return conn.execute(
        "SELECT u.id, u.nome, u.email, u.perfil FROM tokens t "
        "JOIN usuarios u ON u.id = t.usuario_id "
        "WHERE t.token_hash = ? AND t.expira_em > ?",
        (token_hash, agora),
    ).fetchone()


def remover(conn, token_hash) -> None:
    conn.execute("DELETE FROM tokens WHERE token_hash = ?", (token_hash,))


def remover_expirados(conn, agora) -> None:
    conn.execute("DELETE FROM tokens WHERE expira_em <= ?", (agora,))
