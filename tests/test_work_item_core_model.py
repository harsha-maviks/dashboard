import uuid


def test_work_item_core_fields_and_uuid_identity():
    from app.models.work_item import WorkItem

    assert WorkItem.__tablename__ == "work_items"
    for field_name in (
        "id",
        "project_id",
        "ticket_key",
        "title",
        "description",
        "item_type",
        "priority",
        "story_points",
        "status_id",
        "reporter_id",
    ):
        assert field_name in WorkItem.__table__.columns

    id_column = WorkItem.__table__.columns["id"]
    ticket_key_column = WorkItem.__table__.columns["ticket_key"]
    assert id_column.primary_key
    assert id_column.default.arg.__name__ == uuid.uuid4.__name__
    assert ticket_key_column.unique
    assert ticket_key_column.index
    assert ticket_key_column.nullable is False
    assert WorkItem.__table__.columns["project_id"].nullable is False
    assert WorkItem.__table__.columns["title"].nullable is False
    assert WorkItem.__table__.columns["status_id"].nullable is False
    assert WorkItem.__table__.columns["reporter_id"].nullable is False


def test_work_item_defaults_and_nullable_story_points():
    from app.models.enums import (
        DEFAULT_WORK_ITEM_PRIORITY,
        DEFAULT_WORK_ITEM_TYPE,
        WorkItemPriority,
        WorkItemType,
    )
    from app.models.work_item import WorkItem

    item_type_column = WorkItem.__table__.columns["item_type"]
    priority_column = WorkItem.__table__.columns["priority"]
    story_points_column = WorkItem.__table__.columns["story_points"]

    assert item_type_column.default.arg is DEFAULT_WORK_ITEM_TYPE
    assert item_type_column.default.arg is WorkItemType.STORY
    assert priority_column.default.arg is DEFAULT_WORK_ITEM_PRIORITY
    assert priority_column.default.arg is WorkItemPriority.MEDIUM
    assert story_points_column.nullable is True


def test_work_item_lookup_indexes():
    from app.models.work_item import WorkItem

    ticket_key_column = WorkItem.__table__.columns["ticket_key"]
    assert ticket_key_column.index
    assert ticket_key_column.unique

    indexes = {index.name: [column.name for column in index.columns]
               for index in WorkItem.__table__.indexes}
    assert indexes["idx_workitem_project_sprint"] == ["project_id", "sprint_id"]
    assert indexes["idx_workitem_status_priority"] == ["status_id", "priority"]


def test_work_item_hierarchy_sprint_and_assignee_relationships():
    from app.models.work_item import WorkItem

    sprint_fk = next(iter(WorkItem.__table__.columns["sprint_id"].foreign_keys))
    parent_fk = next(iter(WorkItem.__table__.columns["parent_id"].foreign_keys))
    assignee_fk = next(iter(WorkItem.__table__.columns["assignee_id"].foreign_keys))

    assert sprint_fk.target_fullname == "sprints.id"
    assert sprint_fk.ondelete == "SET NULL"
    assert WorkItem.__table__.columns["sprint_id"].nullable is True
    assert parent_fk.target_fullname == "work_items.id"
    assert parent_fk.ondelete == "CASCADE"
    assert assignee_fk.target_fullname == "users.id"
    assert assignee_fk.ondelete == "SET NULL"

    assert "parent" in WorkItem.__mapper__.relationships
    assert "children" in WorkItem.__mapper__.relationships
    assert "sprint" in WorkItem.__mapper__.relationships
    assert "assignee" in WorkItem.__mapper__.relationships
    assert "reporter" in WorkItem.__mapper__.relationships
