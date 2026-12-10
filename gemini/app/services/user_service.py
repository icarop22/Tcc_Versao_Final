"""Serviço de gerenciamento de usuários."""
import sqlite3

from app.config import ROLE_ADMIN
from app.exceptions import ConflictError, NotFoundError
from app.repositories.connection import atomic_transaction
from app.repositories.user_repository import UserRepository
from app.security import hash_password


class UserService:
    def __init__(self, conn: sqlite3.Connection) -> None:
        self._conn = conn
        self._users = UserRepository(conn)

    def list_users(self, requester: dict) -> list[dict]:
        users = self._users.list_all()
        if requester["perfil"] == ROLE_ADMIN:
            return users
        return [
            {
                "id": user["id"],
                "nome": user["nome"],
                "email": None,
                "perfil": user["perfil"],
            }
            for user in users
        ]

    def create_user(
        self,
        nome: str,
        email: str,
        senha: str,
        perfil: str,
    ) -> dict:
        with atomic_transaction(self._conn):
            if self._users.get_by_email(email) is not None:
                raise ConflictError("Já existe um usuário cadastrado com este e-mail")
            return self._users.create(
                nome=nome,
                email=email,
                senha_hash=hash_password(senha),
                perfil=perfil,
            )

    def update_user(
        self,
        user_id: int,
        admin_user: dict,
        nome: str,
        email: str,
        perfil: str,
        senha: str | None = None,
    ) -> dict:
        with atomic_transaction(self._conn):
            current = self._users.get_by_id(user_id)
            if current is None:
                raise NotFoundError("Usuário não encontrado")

            existing_email = self._users.get_by_email(email)
            if existing_email is not None and existing_email["id"] != user_id:
                raise ConflictError("E-mail já pertence a outro usuário")

            if perfil != current["perfil"]:
                if user_id == admin_user["id"]:
                    raise ConflictError("O administrador não pode alterar o próprio perfil")
                if self._users.participates_in_presentation(user_id):
                    raise ConflictError(
                        "Não é possível alterar o perfil de um usuário vinculado a apresentações"
                    )

            new_hash = hash_password(senha) if senha is not None else None
            return self._users.update(
                user_id=user_id,
                nome=nome,
                email=email,
                perfil=perfil,
                senha_hash=new_hash,
            )
