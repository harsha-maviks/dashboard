import uuid

import pytest
from pydantic import ValidationError


def test_work_item_create_accepts_valid_payload():
    from app.models.enums import WorkItemPriority, WorkItemType
    from app.schemas.work_item import WorkItemCreate

    payload = WorkItemCreate(
        project_id=uuid.uuid4(),
        title="Add dashboard",
        status_id=uuid.uuid4(),
        story_points=8,
    )

    assert payload.title == "Add dashboard"
    assert payload.story_points == 8
    assert payload.item_type is WorkItemType.STORY
    assert payload.priority is WorkItemPriority.MEDIUM


@pytest.mark.parametrize("title", ["", "AB", "A" * 256])
def test_work_item_create_rejects_invalid_title(title):
    from app.schemas.work_item import WorkItemCreate

    with pytest.raises(ValidationError):
        WorkItemCreate(
            project_id=uuid.uuid4(),
            title=title,
            status_id=uuid.uuid4(),
        )


@pytest.mark.parametrize("story_points", [-1, 101])
def test_work_item_create_rejects_out_of_range_story_points(story_points):
    from app.schemas.work_item import WorkItemCreate

    with pytest.raises(ValidationError):
        WorkItemCreate(
            project_id=uuid.uuid4(),
            title="Valid title",
            status_id=uuid.uuid4(),
            story_points=story_points,
        )


def test_work_item_update_accepts_partial_enum_values():
    from app.models.enums import WorkItemPriority, WorkItemType
    from app.schemas.work_item import WorkItemUpdate

    empty = WorkItemUpdate()
    assert empty.model_dump(exclude_unset=True) == {}

    update = WorkItemUpdate(
        title="Updated title",
        item_type="BUG",
        priority="HIGH",
        story_points=13,
    )
    assert update.title == "Updated title"
    assert update.item_type is WorkItemType.BUG
    assert update.priority is WorkItemPriority.HIGH
    assert update.story_points == 13


@pytest.mark.parametrize(
    "payload",
    [
        {"title": "AB"},
        {"title": "A" * 256},
        {"story_points": -1},
        {"story_points": 101},
        {"item_type": "FEATURE"},
        {"priority": "CRITICAL"},
    ],
)
def test_work_item_update_rejects_invalid_values(payload):
    from app.schemas.work_item import WorkItemUpdate

    with pytest.raises(ValidationError):
        WorkItemUpdate.model_validate(payload)
