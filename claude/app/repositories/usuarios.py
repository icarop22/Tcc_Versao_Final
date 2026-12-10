def existe_algum(conn) -> bool:
    return conn.execute("SELECT 1 FROM usuarios LIMIT 1").fetchone() is not None


def inserir(conn, email, senha_hash, perfil, nome, id_=None) -> int:
    return conn.execute(
        "INSERT INTO usuarios (id, email, senha_hash, perfil, nome) VALUES (?, ?, ?, ?, ?)",
        (id_, email, senha_hash, perfil, nome),
    ).lastrowid


def por_email(conn, email):
    return conn.execute("SELECT * FROM usuarios WHERE email = ?", (email,)).fetchone()


def por_id(conn, id_):
    return conn.execute("SELECT * FROM usuarios WHERE id = ?", (id_,)).fetchone()


def listar(conn) -> list[dict]:
    return [dict(l) for l in conn.execute("SELECT id, nome, email, perfil FROM usuarios ORDER BY id")]


def atualizar(conn, id_, nome, email, perfil, senha_hash) -> None:
    """senha_hash None mantém a senha atual."""
    conn.execute(
        "UPDATE usuarios SET nome = ?, email = ?, perfil = ?, "
        "senha_hash = COALESCE(?, senha_hash) WHERE id = ?",
        (nome, email, perfil, senha_hash, id_),
    )


def tem_coluna_nome(conn) -> bool:
    return any(c["name"] == "nome" for c in conn.execute("PRAGMA table_info(usuarios)"))


def criar_coluna_nome(conn) -> None:
    conn.execute("ALTER TABLE usuarios ADD COLUMN nome TEXT NOT NULL DEFAULT ''")
    conn.execute("UPDATE usuarios SET nome = email")


def nomear(conn, email, nome) -> None:
    conn.execute("UPDATE usuarios SET nome = ? WHERE email = ?", (nome, email))
