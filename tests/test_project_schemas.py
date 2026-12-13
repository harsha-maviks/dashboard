import pytest
from pydantic import ValidationError


def test_project_create_accepts_valid_name_and_key():
    from app.schemas.project import ProjectCreate

    project = ProjectCreate(name="Dashboard", key="DB")

    assert project.name == "Dashboard"
    assert project.key == "DB"


@pytest.mark.parametrize(
    ("name", "key"),
    [
        ("A", "DB"),
        ("A" * 101, "DB"),
        ("Dashboard", "A"),
        ("Dashboard", "ABCDEFGHIJK"),
        ("Dashboard", "db"),
        ("Dashboard", "D1"),
    ],
)
def test_project_create_rejects_invalid_name_or_key(name, key):
    from app.schemas.project import ProjectCreate

    with pytest.raises(ValidationError):
        ProjectCreate(name=name, key=key)


def test_project_create_description_is_optional():
    from app.schemas.project import ProjectCreate

    omitted = ProjectCreate(name="Dashboard", key="DB")
    explicit_null = ProjectCreate(
        name="Dashboard",
        key="DB",
        description=None,
    )
    with_description = ProjectCreate(
        name="Dashboard",
        key="DB",
        description="Delivery dashboard",
    )

    assert omitted.description is None
    assert explicit_null.description is None
    assert with_description.description == "Delivery dashboard"
