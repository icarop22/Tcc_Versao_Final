"""Serviço de autenticação, emissão e revogação de tokens."""
import sqlite3
import time

from app.config import TOKEN_TTL_SECONDS
from app.exceptions import UnauthorizedError
from app.repositories.connection import atomic_transaction
from app.repositories.user_repository import SessionRepository, UserRepository
from app.security import generate_access_token, hash_token, verify_password


class AuthService:
    def __init__(self, conn: sqlite3.Connection) -> None:
        self._conn = conn
        self._users = UserRepository(conn)
        self._sessions = SessionRepository(conn)

    def login(self, email: str, senha: str) -> dict:
        user = self._users.get_by_email(email)
        if user is None or not verify_password(senha, user["senha_hash"]):
            raise UnauthorizedError("Credenciais inválidas")

        token = generate_access_token()
        expires_at = time.time() + TOKEN_TTL_SECONDS
        with atomic_transaction(self._conn):
            self._sessions.save(hash_token(token), user["id"], expires_at)

        return {
            "access_token": token,
            "token_type": "bearer",
            "perfil": user["perfil"],
        }

    def logout(self, token: str) -> None:
        with atomic_transaction(self._conn):
            self._sessions.delete(hash_token(token))

    def authenticate(self, token: str) -> dict:
        user = self._sessions.get_active_user(hash_token(token), time.time())
        if user is None:
            raise UnauthorizedError("Token inválido ou expirado")
        return user
