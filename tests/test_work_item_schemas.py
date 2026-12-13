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
