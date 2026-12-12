import uuid

import pytest


def test_sprint_model_create_planned_sprint_fields():
    from app.models.sprint import Sprint
    from app.models.enums import SprintStatus

    assert Sprint.__tablename__ == "sprints"
    for field_name in (
        "id",
        "project_id",
        "name",
        "goal",
        "start_date",
        "end_date",
        "status",
        "created_at",
    ):
        assert field_name in Sprint.__table__.columns

    id_column = Sprint.__table__.columns["id"]
    project_id_column = Sprint.__table__.columns["project_id"]
    status_column = Sprint.__table__.columns["status"]

    assert id_column.primary_key
    assert id_column.default.arg.__name__ == uuid.uuid4.__name__
    assert project_id_column.nullable is False
    assert project_id_column.index
    assert Sprint.__table__.columns["name"].nullable is False
    assert Sprint.__table__.columns["goal"].nullable is True
    assert Sprint.__table__.columns["start_date"].nullable is True
    assert Sprint.__table__.columns["end_date"].nullable is True
    assert status_column.default.arg is SprintStatus.PLANNED
    assert status_column.nullable is False


def test_sprint_status_accepts_only_supported_values():
    from app.models.enums import SprintStatus
    from app.models.sprint import Sprint

    assert {status.value for status in SprintStatus} == {
        "PLANNED",
        "ACTIVE",
        "COMPLETED",
    }

    sprint = Sprint(project_id=uuid.uuid4(), name="Sprint 1")
    sprint.status = "ACTIVE"
    assert sprint.status is SprintStatus.ACTIVE

    with pytest.raises(ValueError, match="PLANNED, ACTIVE, COMPLETED"):
        sprint.status = "CANCELLED"


def test_sprint_project_status_index_and_cascade():
    from app.models.sprint import Sprint

    project_fk = next(iter(Sprint.__table__.columns["project_id"].foreign_keys))
    assert project_fk.target_fullname == "projects.id"
    assert project_fk.ondelete == "CASCADE"

    index = next(
        (item for item in Sprint.__table__.indexes if item.name == "idx_sprint_project_status"),
        None,
    )
    assert index is not None
    assert [column.name for column in index.columns] == ["project_id", "status"]
