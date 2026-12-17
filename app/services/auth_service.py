import bcrypt

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.user import User


class AuthService:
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
