"""Funções criptográficas para hash de senha e tokens opacos."""
import hashlib
import hmac
import secrets

_PBKDF2_ALGORITHM = "sha256"
_PBKDF2_ITERATIONS = 260_000
_SALT_BYTES = 16


def hash_password(raw_password: str) -> str:
    """Gera hash PBKDF2-HMAC-SHA256 com salt aleatório."""
    salt = secrets.token_hex(_SALT_BYTES)
    derived = hashlib.pbkdf2_hmac(
        _PBKDF2_ALGORITHM,
        raw_password.encode("utf-8"),
        salt.encode("ascii"),
        _PBKDF2_ITERATIONS,
    )
    return f"{salt}${derived.hex()}"


def verify_password(raw_password: str, stored_hash: str) -> bool:
    """Valida senha em texto puro contra o hash armazenado em tempo constante."""
    try:
        salt, expected_hex = stored_hash.split("$", 1)
    except ValueError:
        return False
    derived = hashlib.pbkdf2_hmac(
        _PBKDF2_ALGORITHM,
        raw_password.encode("utf-8"),
        salt.encode("ascii"),
        _PBKDF2_ITERATIONS,
    )
    return hmac.compare_digest(derived.hex(), expected_hex)


def generate_access_token() -> str:
    """Gera token Bearer aleatório criptograficamente seguro."""
    return secrets.token_urlsafe(32)


def hash_token(token: str) -> str:
    """Retorna o digest SHA-256 do token para armazenamento seguro."""
    return hashlib.sha256(token.encode("utf-8")).hexdigest()
