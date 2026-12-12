import uuid

import pytest


def test_workflow_state_model_stores_required_fields():
    from app.models.enums import DEFAULT_STATE_CATEGORY
    from app.models.workflow_state import WorkflowState

    assert WorkflowState.__tablename__ == "workflow_states"
    for field_name in ("id", "project_id", "name", "category", "position"):
        assert field_name in WorkflowState.__table__.columns

    id_column = WorkflowState.__table__.columns["id"]
    project_id_column = WorkflowState.__table__.columns["project_id"]
    name_column = WorkflowState.__table__.columns["name"]
    category_column = WorkflowState.__table__.columns["category"]
    position_column = WorkflowState.__table__.columns["position"]

    assert id_column.primary_key
    assert id_column.default.arg.__name__ == uuid.uuid4.__name__
    assert project_id_column.nullable is False
    assert project_id_column.index
    assert name_column.nullable is False
    assert category_column.default.arg is DEFAULT_STATE_CATEGORY
    assert category_column.nullable is False
    assert position_column.default.arg == 0
    assert position_column.nullable is False


def test_workflow_state_defaults_category_and_position():
    from app.models.enums import StateCategory
    from app.models.workflow_state import WorkflowState

    state = WorkflowState(project_id=uuid.uuid4(), name="To Do")

    assert state.category is None or state.category is StateCategory.TO_DO
    assert state.position is None or state.position == 0


def test_workflow_state_rejects_unknown_category():
    from app.models.workflow_state import WorkflowState

    state = WorkflowState(project_id=uuid.uuid4(), name="Review")

    with pytest.raises(ValueError, match="TO_DO, IN_PROGRESS, DONE"):
        state.category = "UNKNOWN"


def test_project_delete_cascades_workflow_states():
    from app.models.project import Project
    from app.models.workflow_state import WorkflowState

    project_fk = next(
        iter(WorkflowState.__table__.columns["project_id"].foreign_keys)
    )
    assert project_fk.target_fullname == "projects.id"
    assert project_fk.ondelete == "CASCADE"
    assert "workflow_states" in Project.__mapper__.relationships
    workflow_cascade = Project.__mapper__.relationships["workflow_states"].cascade
    assert workflow_cascade.delete
    assert workflow_cascade.delete_orphan
