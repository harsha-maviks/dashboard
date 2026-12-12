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


def test_work_item_type_contains_all_supported_types():
    from app.models.enums import WorkItemType

    assert {item_type.value for item_type in WorkItemType} == {
        "EPIC",
        "STORY",
        "TASK",
        "BUG",
    }


def test_story_is_the_default_work_item_type():
    from app.models.enums import DEFAULT_WORK_ITEM_TYPE, WorkItemType

    assert DEFAULT_WORK_ITEM_TYPE is WorkItemType.STORY
