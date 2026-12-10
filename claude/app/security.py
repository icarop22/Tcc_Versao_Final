"""Hash de senhas (scrypt) e geração de tokens opacos."""
import hashlib
import hmac
import secrets

_N, _R, _P = 2**14, 8, 1


def gerar_hash_senha(senha: str) -> str:
    sal = secrets.token_bytes(16)
    digest = hashlib.scrypt(senha.encode(), salt=sal, n=_N, r=_R, p=_P)
    return f"{sal.hex()}${digest.hex()}"


def conferir_senha(senha: str, armazenado: str) -> bool:
    sal, esperado = armazenado.split("$")
    digest = hashlib.scrypt(senha.encode(), salt=bytes.fromhex(sal), n=_N, r=_R, p=_P)
    return hmac.compare_digest(digest.hex(), esperado)


def gerar_token() -> str:
    return secrets.token_urlsafe(32)


def hash_token(token: str) -> str:
    """O banco guarda apenas o hash do token."""
    return hashlib.sha256(token.encode()).hexdigest()
