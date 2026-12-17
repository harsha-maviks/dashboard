import bcrypt
import jwt
import os
from datetime import datetime, timedelta, timezone
from typing import Any
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.exceptions import PermissionDeniedException, ScrumDomainException
from app.models.user import User


class AuthService:
    @staticmethod
    def _secret_key() -> str:
        secret = os.getenv("JWT_SECRET_KEY")
        if not secret:
            raise ScrumDomainException(
                "JWT_SECRET_KEY must be configured in the runtime environment."
            )
        return secret

    @staticmethod
    def _algorithm() -> str:
        return os.getenv("JWT_ALGORITHM", "HS256")

    @staticmethod
    def hash_password(password: str) -> str:
        return bcrypt.hashpw(
            password.encode("utf-8"),
            bcrypt.gensalt(),
        ).decode("utf-8")

    @staticmethod
    def verify_password(plain_password: str, hashed_password: str) -> bool:
        try:
            return bcrypt.checkpw(
                plain_password.encode("utf-8"),
                hashed_password.encode("utf-8"),
            )
        except (TypeError, ValueError):
            return False

    def authenticate_user(
        self,
        db: Session,
        email: str,
        password: str,
    ) -> User | None:
        user = db.execute(
            select(User).where(User.email == email)
        ).scalar_one_or_none()
        if not user:
            return None
        if not self.verify_password(password, user.password_hash):
            return None
        return user

    @classmethod
    def create_access_token(cls, user_id: UUID, role: str) -> str:
        expires_at = datetime.now(timezone.utc) + timedelta(
            minutes=int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "480"))
        )
        return jwt.encode(
            {"sub": str(user_id), "role": role, "exp": expires_at},
            cls._secret_key(),
            algorithm=cls._algorithm(),
        )

    @classmethod
    def decode_access_token(cls, token: str) -> dict[str, Any]:
        return jwt.decode(
            token,
            cls._secret_key(),
            algorithms=[cls._algorithm()],
        )

    @staticmethod
    def validate_role_permission(
        user_role: str,
        required_roles: list[str],
        user_id: str = "CURRENT_USER",
        action: str = "EXECUTE_OPERATION",
    ) -> None:
        if user_role not in required_roles:
            raise PermissionDeniedException(
                user_id=user_id,
                required_role=",".join(required_roles),
                action=action,
            )
