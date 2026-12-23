from types import SimpleNamespace
from uuid import uuid4

import pytest

from app.core.exceptions import ScrumDomainException, WorkItemNotFoundException
from app.models.project import Project
from app.models.work_item import WorkItem
from app.services.work_item_service import WorkItemService


class ScalarResult:
    def __init__(self, value):
        self.value = value

    def scalar_one_or_none(self):
        return self.value

    def scalar(self):
        return self.value


class FakeSession:
    def __init__(self, project=None, item_count=0, parent=None):
        self.project = project
        self.item_count = item_count
        self.parent = parent
        self.added = []
        self.commits = 0

    def execute(self, statement):
        sql = str(statement)
        if "FROM projects" in sql:
            return ScalarResult(self.project)
        if "count(work_items.id)" in sql:
            return ScalarResult(self.item_count)
        if "FROM work_items" in sql:
            return ScalarResult(self.parent)
        raise AssertionError(f"Unexpected statement: {sql}")

    def add(self, item):
        self.added.append(item)

    def commit(self):
        self.commits += 1

    def refresh(self, item):
        return None


def payload(status_id, parent_id=None):
    return SimpleNamespace(
        title="Create backlog item",
        description="A detailed description",
        item_type=SimpleNamespace(value="STORY"),
        priority=SimpleNamespace(value="MEDIUM"),
        story_points=5,
        status_id=status_id,
        assignee_id=uuid4(),
        sprint_id=uuid4(),
        parent_id=parent_id,
    )


def test_create_work_item_uses_next_project_ticket_key():
    project_id = uuid4()
    creator_id = uuid4()
    project = SimpleNamespace(id=project_id, key="PROJ")
    db = FakeSession(project=project, item_count=4)
    schema = payload(uuid4())

    item = WorkItemService().create_work_item(db, project_id, schema, creator_id)

    assert item.ticket_key == "PROJ-5"
    assert item.project_id == project_id
    assert item.reporter_id == creator_id
    assert item.title == schema.title
    assert item.description == schema.description
    assert item.story_points == schema.story_points
    assert item.assignee_id == schema.assignee_id
    assert item.sprint_id == schema.sprint_id
    assert item.parent_id is None
    assert db.added == [item]
    assert db.commits == 1


def test_create_work_item_rejects_missing_project():
    db = FakeSession(project=None)

    with pytest.raises(ScrumDomainException, match="not found"):
        WorkItemService().create_work_item(
            db, uuid4(), payload(uuid4()), uuid4()
        )

    assert db.commits == 0
    assert db.added == []


def test_create_work_item_rejects_missing_parent():
    project_id = uuid4()
    project = SimpleNamespace(id=project_id, key="PROJ")
    parent_id = uuid4()
    db = FakeSession(project=project, item_count=4, parent=None)

    with pytest.raises(WorkItemNotFoundException) as exc_info:
        WorkItemService().create_work_item(
            db, project_id, payload(uuid4(), parent_id), uuid4()
        )

    assert exc_info.value.details["work_item_id"] == str(parent_id)
    assert db.commits == 0
    assert db.added == []


def test_create_top_level_work_item_without_parent():
    project_id = uuid4()
    project = SimpleNamespace(id=project_id, key="PROJ")
    db = FakeSession(project=project, item_count=0)

    item = WorkItemService().create_work_item(
        db, project_id, payload(uuid4()), uuid4()
    )

    assert item.parent_id is None
