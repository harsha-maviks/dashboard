import uuid

import pytest
from pydantic import ValidationError


def test_sprint_create_accepts_valid_project_and_name():
    from app.schemas.sprint import SprintCreate

    project_id = uuid.uuid4()
    sprint = SprintCreate(project_id=project_id, name="Sprint 1")

    assert sprint.project_id == project_id
    assert sprint.name == "Sprint 1"


@pytest.mark.parametrize("name", ["", "A", "A" * 101])
def test_sprint_create_rejects_invalid_name(name):
    from app.schemas.sprint import SprintCreate

    with pytest.raises(ValidationError):
        SprintCreate(project_id=uuid.uuid4(), name=name)


def test_sprint_create_rejects_invalid_project_id():
    from app.schemas.sprint import SprintCreate

    with pytest.raises(ValidationError):
        SprintCreate(project_id="not-a-uuid", name="Sprint 1")


def test_sprint_update_accepts_partial_values():
    from app.models.enums import SprintStatus
    from app.schemas.sprint import SprintUpdate

    empty = SprintUpdate()
    assert empty.name is None
    assert empty.goal is None
    assert empty.start_date is None
    assert empty.end_date is None
    assert empty.status is None

    update = SprintUpdate(name="Sprint Two", status="ACTIVE")
    assert update.name == "Sprint Two"
    assert update.status is SprintStatus.ACTIVE


@pytest.mark.parametrize("status", ["CANCELLED", "paused", ""])
def test_sprint_update_rejects_invalid_status(status):
    from app.schemas.sprint import SprintUpdate

    with pytest.raises(ValidationError):
        SprintUpdate(status=status)


@pytest.mark.parametrize("name", ["", "A", "A" * 101])
def test_sprint_update_rejects_invalid_name(name):
    from app.schemas.sprint import SprintUpdate

    with pytest.raises(ValidationError):
        SprintUpdate(name=name)


def test_sprint_response_reads_persisted_orm_attributes():
    from datetime import datetime, timezone

    from app.models.enums import SprintStatus
    from app.models.sprint import Sprint
    from app.schemas.sprint import SprintResponse

    sprint_id = uuid.uuid4()
    project_id = uuid.uuid4()
    created_at = datetime.now(timezone.utc)
    start_date = datetime.now(timezone.utc)
    end_date = datetime.now(timezone.utc)
    sprint = Sprint(
        id=sprint_id,
        project_id=project_id,
        name="Sprint One",
        goal="Deliver MVP",
        start_date=start_date,
        end_date=end_date,
        status=SprintStatus.ACTIVE,
        created_at=created_at,
    )

    response = SprintResponse.model_validate(sprint)

    assert response.id == sprint_id
    assert response.project_id == project_id
    assert response.name == "Sprint One"
    assert response.goal == "Deliver MVP"
    assert response.start_date == start_date
    assert response.end_date == end_date
    assert response.status is SprintStatus.ACTIVE
    assert response.created_at == created_at
    assert SprintResponse.model_config["from_attributes"] is True
