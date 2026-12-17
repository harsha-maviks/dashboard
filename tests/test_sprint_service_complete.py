from types import SimpleNamespace
from uuid import uuid4

import pytest

from app.core.exceptions import SprintStateConflictException
from app.models.enums import SprintStatus
from app.services.sprint_service import SprintService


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


class CompletionSession:
    def __init__(self, results):
        self.results = list(results)
        self.commits = 0
        self.refreshed = []

    def execute(self, statement):
        return self.results.pop(0)

    def commit(self):
        self.commits += 1

    def refresh(self, value):
        self.refreshed.append(value)


def sprint(status=SprintStatus.ACTIVE):
    return SimpleNamespace(id=uuid4(), status=status)


def item(status_name, sprint_id):
    return SimpleNamespace(
        sprint_id=sprint_id,
        status_state=SimpleNamespace(name=status_name),
    )


def test_complete_sprint_rolls_incomplete_items_to_backlog():
    source = sprint()
    done = item("DONE", source.id)
    incomplete = item("IN_PROGRESS", source.id)
    db = CompletionSession([
        ScalarResult(source),
        ScalarResult([done, incomplete]),
    ])

    returned = SprintService().complete_sprint(db, source.id)

    assert returned is source
    assert incomplete.sprint_id is None
    assert done.sprint_id == source.id
    assert source.status == SprintStatus.COMPLETED
    assert db.commits == 1
    assert db.refreshed == [source]


def test_complete_sprint_rolls_incomplete_items_to_target_sprint():
    source = sprint()
    target_id = uuid4()
    incomplete = item("TO_DO", source.id)
    db = CompletionSession([
        ScalarResult(source),
        ScalarResult([incomplete]),
    ])

    SprintService().complete_sprint(db, source.id, target_id)

    assert incomplete.sprint_id == target_id
    assert source.status == SprintStatus.COMPLETED
    assert db.commits == 1


@pytest.mark.parametrize(
    ("stored_sprint",),
    [
        (None,),
        (sprint(SprintStatus.PLANNED),),
        (sprint(SprintStatus.COMPLETED),),
    ],
)
def test_reject_completion_when_sprint_missing_or_not_active(stored_sprint):
    sprint_id = uuid4()
    db = CompletionSession([ScalarResult(stored_sprint)])

    with pytest.raises(SprintStateConflictException):
        SprintService().complete_sprint(db, sprint_id)

    assert db.commits == 0
    assert db.refreshed == []
