import pytest


def test_user_role_contains_all_supported_roles():
    from app.models.enums import UserRole

    assert {role.value for role in UserRole} == {
        "ADMIN",
        "PRODUCT_OWNER",
        "SCRUM_MASTER",
        "DEVELOPER",
    }


def test_developer_is_the_default_user_role():
    from app.models.enums import DEFAULT_USER_ROLE, UserRole

    assert DEFAULT_USER_ROLE is UserRole.DEVELOPER
