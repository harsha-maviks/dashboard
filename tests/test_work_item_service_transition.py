from types import SimpleNamespace
from uuid import uuid4

import pytest

from app.core.exceptions import (
    InvalidStateTransitionException,
    WorkItemNotFoundException,
)
from app.services.work_item_service import WorkItemService


class ScalarResult:
    def __init__(self, value):
        self.value = value

    def scalar_one_or_none(self):
        return self.value

    def scalars(self):
        return ScalarListResult(self.value if isinstance(self.value, list) else [])


class ScalarListResult:
    def __init__(self, values):
        self.values = values

    def all(self):
        return self.values


class TransitionSession:
    def __init__(self, results):
        self.results = list(results)
        self.commits = 0

    def execute(self, statement):
        return self.results.pop(0)

    def commit(self):
        self.commits += 1

    def refresh(self, item):
        return None


def state(name):
    return SimpleNamespace(name=name)


def item(status_name):
    return SimpleNamespace(
        id=uuid4(),
        project_id=uuid4(),
        status_id=uuid4(),
        status_state=state(status_name),
    )


def test_valid_transition_is_persisted_and_returned():
    work_item = item("TO_DO")
    target = SimpleNamespace(id=uuid4())
    db = TransitionSession([ScalarResult(work_item), ScalarResult([]), ScalarResult(target)])

    returned = WorkItemService().transition_status(
        db, work_item.id, "IN_PROGRESS", uuid4()
    )

    assert returned is work_item
    assert work_item.status_id == target.id
    assert db.commits == 1


def test_missing_work_item_is_rejected():
    item_id = uuid4()
    db = TransitionSession([ScalarResult(None)])

    with pytest.raises(WorkItemNotFoundException) as exc_info:
        WorkItemService().transition_status(db, item_id, "DONE", uuid4())

    assert exc_info.value.details["work_item_id"] == str(item_id)
    assert db.commits == 0


def test_invalid_transition_is_not_persisted():
    work_item = item("REVIEW")
    db = TransitionSession([ScalarResult(work_item), ScalarResult([])])

    original_status_id = work_item.status_id
    with pytest.raises(InvalidStateTransitionException):
        WorkItemService().transition_status(db, work_item.id, "TO_DO", uuid4())

    assert work_item.status_id == original_status_id
    assert db.commits == 0


def test_done_is_rejected_with_incomplete_child_and_not_persisted():
    work_item = item("IN_PROGRESS")
    incomplete_child = item("IN_PROGRESS")
    db = TransitionSession([ScalarResult(work_item), ScalarResult([incomplete_child])])
    original_status_id = work_item.status_id

    with pytest.raises(InvalidStateTransitionException) as exc_info:
        WorkItemService().transition_status(db, work_item.id, "DONE", uuid4())

    assert "1" in exc_info.value.details["reason"]
    assert work_item.status_id == original_status_id
    assert db.commits == 0


def test_direct_todo_to_done_cancellation_is_persisted():
    work_item = item("TO_DO")
    complete_child = item("DONE")
    target = SimpleNamespace(id=uuid4())
    db = TransitionSession([
        ScalarResult(work_item),
        ScalarResult([complete_child]),
        ScalarResult(target),
    ])

    WorkItemService().transition_status(db, work_item.id, "DONE", uuid4())

    assert work_item.status_id == target.id
    assert db.commits == 1
