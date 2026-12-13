import pytest
from pydantic import ValidationError


def test_user_create_accepts_name_and_password_bounds():
    from app.schemas.auth import UserCreate

    valid = UserCreate(
        email="user@example.com",
        password="password",
        full_name="AB",
    )
    assert valid.full_name == "AB"
    assert valid.password == "password"

    valid_long = UserCreate(
        email="user@example.com",
        password="x" * 64,
        full_name="A" * 100,
    )
    assert len(valid_long.password) == 64
    assert len(valid_long.full_name) == 100


@pytest.mark.parametrize(
    ("full_name", "password"),
    [
        ("A", "password"),
        ("A" * 101, "password"),
        ("Valid Name", "1234567"),
        ("Valid Name", "x" * 65),
    ],
)
def test_user_create_rejects_out_of_bounds_values(full_name, password):
    from app.schemas.auth import UserCreate

    with pytest.raises(ValidationError):
        UserCreate(
            email="user@example.com",
            password=password,
            full_name=full_name,
        )


def test_user_login_accepts_valid_input():
    from app.schemas.auth import UserLogin

    login = UserLogin(email="user@example.com", password="password")

    assert login.email == "user@example.com"
    assert login.password == "password"


@pytest.mark.parametrize(
    "payload",
    [
        {},
        {"email": "user@example.com"},
        {"password": "password"},
        {"email": "not-an-email", "password": "password"},
        {"email": "user@example.com", "password": ""},
        {"email": "user@example.com", "password": "x" * 65},
    ],
)
def test_user_login_rejects_missing_or_malformed_input(payload):
    from app.schemas.auth import UserLogin

    with pytest.raises(ValidationError):
        UserLogin.model_validate(payload)
