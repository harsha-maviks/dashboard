from types import SimpleNamespace

import pytest

from app.services.auth_service import AuthService


class ScalarResult:
    def __init__(self, value):
        self.value = value

    def scalar_one_or_none(self):
        return self.value


class AuthenticationSession:
    def __init__(self, user):
        self.user = user

    def execute(self, statement):
        return ScalarResult(self.user)


def test_hash_password_returns_bcrypt_hash():
    password_hash = AuthService.hash_password("correct horse")

    assert password_hash != "correct horse"
    assert password_hash.startswith("$2")


def test_verify_matching_password():
    password_hash = AuthService.hash_password("correct horse")

    assert AuthService.verify_password("correct horse", password_hash)


def test_reject_non_matching_password():
    password_hash = AuthService.hash_password("correct horse")

    assert not AuthService.verify_password("wrong password", password_hash)


def test_authenticate_user_with_valid_credentials():
    password_hash = AuthService.hash_password("correct horse")
    user = SimpleNamespace(email="user@example.com", password_hash=password_hash)
    db = AuthenticationSession(user)

    returned = AuthService().authenticate_user(
        db, "user@example.com", "correct horse"
    )

    assert returned is user


@pytest.mark.parametrize(
    ("user", "password"),
    [
        (None, "correct horse"),
        (
            SimpleNamespace(
                email="user@example.com",
                password_hash=AuthService.hash_password("correct horse"),
            ),
            "wrong password",
        ),
    ],
)
def test_authenticate_user_rejects_invalid_credentials(user, password):
    db = AuthenticationSession(user)

    returned = AuthService().authenticate_user(
        db, "user@example.com", password
    )

    assert returned is None
