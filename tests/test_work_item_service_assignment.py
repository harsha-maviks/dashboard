from types import SimpleNamespace
from uuid import uuid4

import pytest

from app.core.exceptions import WorkItemNotFoundException
from app.services.work_item_service import WorkItemService


class ScalarResult:
    def __init__(self, value):
        self.value = value

    def scalar_one_or_none(self):
        return self.value


class AssignmentSession:
    def __init__(self, item):
        self.item = item
        self.commits = 0
        self.refreshed = []

    def execute(self, statement):
        return ScalarResult(self.item)

    def commit(self):
        self.commits += 1

    def refresh(self, item):
        self.refreshed.append(item)


def test_assign_existing_work_item():
    item = SimpleNamespace(id=uuid4(), assignee_id=None)
    assignee_id = uuid4()
    db = AssignmentSession(item)

    returned = WorkItemService().assign_user(
        db, item.id, assignee_id, uuid4()
    )

    assert returned is item
    assert item.assignee_id == assignee_id
    assert db.commits == 1
    assert db.refreshed == [item]


def test_unassign_existing_work_item():
    item = SimpleNamespace(id=uuid4(), assignee_id=uuid4())
    db = AssignmentSession(item)

    returned = WorkItemService().assign_user(db, item.id, None, uuid4())

    assert returned is item
    assert item.assignee_id is None
    assert db.commits == 1
    assert db.refreshed == [item]


@pytest.mark.parametrize("assignee_id", [None, lambda: uuid4()])
def test_missing_work_item_rejects_assignment_or_unassignment(assignee_id):
    item_id = uuid4()
    db = AssignmentSession(None)
    if callable(assignee_id):
        assignee_id = assignee_id()

    with pytest.raises(WorkItemNotFoundException) as exc_info:
        WorkItemService().assign_user(db, item_id, assignee_id, uuid4())

    assert exc_info.value.details["work_item_id"] == str(item_id)
    assert db.commits == 0
    assert db.refreshed == []
