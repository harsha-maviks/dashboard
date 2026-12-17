from datetime import datetime, timezone
from types import SimpleNamespace
from uuid import uuid4

import pytest

from app.core.exceptions import ScrumDomainException, SprintStateConflictException
from app.models.enums import SprintStatus
from app.models.sprint import Sprint
from app.services.sprint_service import SprintService


class ScalarResult:
    def __init__(self, value):
        self.value = value

    def scalar_one_or_none(self):
        return self.value


class SprintSession:
    def __init__(self, results):
        self.results = list(results)
        self.added = []
        self.commits = 0
        self.refreshed = []

    def execute(self, statement):
        return self.results.pop(0)

    def add(self, value):
        self.added.append(value)

    def commit(self):
        self.commits += 1

    def refresh(self, value):
        self.refreshed.append(value)


def sprint_schema():
    return SimpleNamespace(
        name="Sprint 1",
        goal="Deliver the backlog",
        start_date=datetime(2026, 1, 1, tzinfo=timezone.utc),
        end_date=datetime(2026, 1, 14, tzinfo=timezone.utc),
    )


def test_create_planned_sprint():
    project_id = uuid4()
    db = SprintSession([])
    schema = sprint_schema()

    sprint = SprintService().create_sprint(db, project_id, schema)

    assert sprint.project_id == project_id
    assert sprint.name == schema.name
    assert sprint.goal == schema.goal
    assert sprint.start_date == schema.start_date
    assert sprint.end_date == schema.end_date
    assert sprint.status == SprintStatus.PLANNED
    assert db.added == [sprint]
    assert db.commits == 1
    assert db.refreshed == [sprint]


def test_start_planned_sprint_when_project_has_no_active_sprint():
    project_id = uuid4()
    sprint = Sprint(
        id=uuid4(),
        project_id=project_id,
        name="Sprint 1",
        status=SprintStatus.PLANNED,
    )
    db = SprintSession([ScalarResult(None), ScalarResult(sprint)])

    returned = SprintService().start_sprint(db, sprint.id, project_id)

    assert returned is sprint
    assert sprint.status == SprintStatus.ACTIVE
    assert db.commits == 1
    assert db.refreshed == [sprint]


def test_prevent_start_when_project_has_active_sprint():
    project_id = uuid4()
    sprint_id = uuid4()
    active_sprint = SimpleNamespace(id=uuid4())
    sprint = SimpleNamespace(status=SprintStatus.PLANNED)
    db = SprintSession([ScalarResult(active_sprint), ScalarResult(sprint)])

    with pytest.raises(SprintStateConflictException):
        SprintService().start_sprint(db, sprint_id, project_id)

    assert sprint.status == SprintStatus.PLANNED
    assert db.commits == 0


def test_reject_starting_sprint_not_in_planned_state():
    project_id = uuid4()
    sprint = Sprint(
        id=uuid4(),
        project_id=project_id,
        name="Sprint 1",
        status=SprintStatus.COMPLETED,
    )
    db = SprintSession([ScalarResult(None), ScalarResult(sprint)])

    with pytest.raises(SprintStateConflictException) as exc_info:
        SprintService().start_sprint(db, sprint.id, project_id)

    assert "COMPLETED" in exc_info.value.message
    assert sprint.status == SprintStatus.COMPLETED
    assert db.commits == 0


def test_reject_starting_missing_sprint():
    sprint_id = uuid4()
    db = SprintSession([ScalarResult(None), ScalarResult(None)])

    with pytest.raises(ScrumDomainException, match="not found"):
        SprintService().start_sprint(db, sprint_id, uuid4())

    assert db.commits == 0
