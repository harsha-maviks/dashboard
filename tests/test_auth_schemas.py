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
