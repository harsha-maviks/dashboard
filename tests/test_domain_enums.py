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


def test_work_item_priority_contains_all_supported_priorities():
    from app.models.enums import WorkItemPriority

    assert {priority.value for priority in WorkItemPriority} == {
        "LOW",
        "MEDIUM",
        "HIGH",
        "URGENT",
    }


def test_medium_is_the_default_work_item_priority():
    from app.models.enums import DEFAULT_WORK_ITEM_PRIORITY, WorkItemPriority

    assert DEFAULT_WORK_ITEM_PRIORITY is WorkItemPriority.MEDIUM


def test_sprint_status_contains_all_supported_statuses():
    from app.models.enums import SprintStatus

    assert {status.value for status in SprintStatus} == {
        "PLANNED",
        "ACTIVE",
        "COMPLETED",
    }


def test_planned_is_the_default_sprint_status():
    from app.models.enums import DEFAULT_SPRINT_STATUS, SprintStatus

    assert DEFAULT_SPRINT_STATUS is SprintStatus.PLANNED


def test_workflow_category_contains_all_supported_categories():
    from app.models.enums import StateCategory

    assert {category.value for category in StateCategory} == {
        "TO_DO",
        "IN_PROGRESS",
        "DONE",
    }


def test_to_do_is_the_default_workflow_category():
    from app.models.enums import DEFAULT_STATE_CATEGORY, StateCategory

    assert DEFAULT_STATE_CATEGORY is StateCategory.TO_DO


def test_workflow_stage_contains_all_supported_stages():
    from app.models.enums import WorkflowStage

    assert {stage.value for stage in WorkflowStage} == {
        "todo",
        "ready",
        "inprogress",
        "inreview",
        "completed",
        "blockers",
        "done",
    }


def test_todo_is_the_default_workflow_stage():
    from app.models.enums import DEFAULT_WORKFLOW_STAGE, WorkflowStage

    assert DEFAULT_WORKFLOW_STAGE is WorkflowStage.TODO


def test_workflow_stage_category_mappings():
    from app.models.enums import (
        STAGE_TO_CATEGORY_MAP,
        StateCategory,
        WorkflowStage,
    )

    assert STAGE_TO_CATEGORY_MAP == {
        WorkflowStage.TODO: StateCategory.TO_DO,
        WorkflowStage.READY: StateCategory.TO_DO,
        WorkflowStage.IN_PROGRESS: StateCategory.IN_PROGRESS,
        WorkflowStage.IN_REVIEW: StateCategory.IN_PROGRESS,
        WorkflowStage.COMPLETED: StateCategory.DONE,
        WorkflowStage.BLOCKERS: StateCategory.IN_PROGRESS,
        WorkflowStage.DONE: StateCategory.DONE,
    }
