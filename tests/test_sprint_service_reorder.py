from uuid import uuid4

import pytest

from app.core.exceptions import BacklogOrderConflictException
from app.services.sprint_service import SprintService


class ScalarResult:
    def __init__(self, value):
        self.value = value

    def scalar_one_or_none(self):
        return self.value


class ReorderSession:
    def __init__(self, items):
        self.items = {item.id: item for item in items}
        self.commits = 0

    def execute(self, statement):
        compiled = statement.compile()
        item_id = next(
            (
                value
                for value in self.items
                if value in compiled.params.values()
            ),
            None,
        )
        return ScalarResult(self.items.get(item_id))

    def commit(self):
        self.commits += 1


class State:
    pass


def work_item(project_id):
    item = State()
    item.id = uuid4()
    item.project_id = project_id
    item.position = 0
    return item


def test_reorder_items_in_requested_project():
    project_id = uuid4()
    first = work_item(project_id)
    second = work_item(project_id)
    db = ReorderSession([first, second])

    SprintService().reorder_backlog(
        db,
        project_id,
        {first.id: 2, second.id: 1},
    )

    assert first.position == 2
    assert second.position == 1
    assert db.commits == 1


def test_reject_item_outside_requested_project_without_commit():
    project_id = uuid4()
    other_project_id = uuid4()
    in_project = work_item(project_id)
    outside = work_item(other_project_id)
    db = ReorderSession([in_project, outside])

    with pytest.raises(BacklogOrderConflictException):
        SprintService().reorder_backlog(
            db,
            project_id,
            {in_project.id: 1, outside.id: 2},
        )

    assert in_project.position == 0
    assert outside.position == 0
    assert db.commits == 0


@pytest.mark.parametrize(
    "item_order_map",
    [
        lambda item_id: {item_id: -1},
        lambda item_id: {item_id: 1, uuid4(): 1},
    ],
)
def test_reject_invalid_or_conflicting_positions(item_order_map):
    project_id = uuid4()
    item = work_item(project_id)
    db = ReorderSession([item])
    order_map = item_order_map(item.id)

    with pytest.raises(BacklogOrderConflictException):
        SprintService().reorder_backlog(db, project_id, order_map)

    assert db.commits == 0


def test_empty_reorder_is_a_no_op():
    db = ReorderSession([])

    SprintService().reorder_backlog(db, uuid4(), {})

    assert db.commits == 0
