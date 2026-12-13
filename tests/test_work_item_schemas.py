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


def test_work_item_response_reads_persisted_orm_attributes():
    from datetime import datetime, timezone

    from app.models.enums import WorkItemPriority, WorkItemType
    from app.models.work_item import WorkItem
    from app.schemas.work_item import WorkItemResponse

    item_id = uuid.uuid4()
    project_id = uuid.uuid4()
    status_id = uuid.uuid4()
    reporter_id = uuid.uuid4()
    assignee_id = uuid.uuid4()
    sprint_id = uuid.uuid4()
    parent_id = uuid.uuid4()
    created_at = datetime.now(timezone.utc)
    updated_at = datetime.now(timezone.utc)
    item = WorkItem(
        id=item_id,
        project_id=project_id,
        ticket_key="DB-101",
        title="Dashboard work",
        item_type=WorkItemType.TASK,
        priority=WorkItemPriority.HIGH,
        story_points=5,
        status_id=status_id,
        assignee_id=assignee_id,
        reporter_id=reporter_id,
        sprint_id=sprint_id,
        parent_id=parent_id,
        created_at=created_at,
        updated_at=updated_at,
    )

    response = WorkItemResponse.model_validate(item)

    assert response.id == item_id
    assert response.project_id == project_id
    assert response.ticket_key == "DB-101"
    assert response.status_id == status_id
    assert response.assignee_id == assignee_id
    assert response.reporter_id == reporter_id
    assert response.sprint_id == sprint_id
    assert response.parent_id == parent_id
    assert response.created_at == created_at
    assert response.updated_at == updated_at
    assert WorkItemResponse.model_config["from_attributes"] is True
