import time

from app.config import TOKEN_MINUTOS
from app.errors import NaoAutenticado
from app.repositories import tokens, usuarios
from app.security import conferir_senha, gerar_hash_senha, gerar_token, hash_token

# Usado quando o e-mail não existe, para o tempo de resposta não revelar isso.
_HASH_FICTICIO = gerar_hash_senha("usuario-inexistente")


def login(conn, email: str, senha: str) -> dict:
    usuario = usuarios.por_email(conn, email)
    armazenado = usuario["senha_hash"] if usuario else _HASH_FICTICIO
    if not conferir_senha(senha, armazenado) or usuario is None:
        raise NaoAutenticado("E-mail ou senha inválidos")
    token = gerar_token()
    agora = time.time()
    tokens.remover_expirados(conn, agora)
    tokens.inserir(conn, hash_token(token), usuario["id"], agora + TOKEN_MINUTOS * 60)
    return {"access_token": token, "token_type": "bearer", "perfil": usuario["perfil"]}


def usuario_autenticado(conn, token: str):
    usuario = tokens.usuario_do_token(conn, hash_token(token), time.time())
    if usuario is None:
        raise NaoAutenticado("Token inválido ou expirado")
    return usuario


def logout(conn, token: str) -> None:
    tokens.remover(conn, hash_token(token))
