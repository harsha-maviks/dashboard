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
