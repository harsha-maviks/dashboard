import pytest

from app.core.exceptions import InvalidStateTransitionException
from app.services.workflow_state import WorkflowStateFactory


@pytest.mark.parametrize(
    ("current_status", "target_status"),
    [
        ("TO_DO", "IN_PROGRESS"),
        ("TO_DO", "DONE"),
        ("IN_PROGRESS", "TO_DO"),
        ("IN_PROGRESS", "REVIEW"),
        ("IN_PROGRESS", "DONE"),
        ("REVIEW", "IN_PROGRESS"),
        ("REVIEW", "DONE"),
        ("DONE", "IN_PROGRESS"),
    ],
)
def test_configured_transition_is_accepted(current_status, target_status):
    state = WorkflowStateFactory.get_state(current_status)

    state.validate_transition(target_status, [])


def test_review_to_todo_transition_is_rejected():
    state = WorkflowStateFactory.get_state("REVIEW")

    with pytest.raises(InvalidStateTransitionException) as exc_info:
        state.validate_transition("TO_DO", [])

    assert exc_info.value.details["current_status"] == "REVIEW"
    assert exc_info.value.details["target_status"] == "TO_DO"


def test_done_transition_rejects_incomplete_children():
    state = WorkflowStateFactory.get_state("IN_PROGRESS")

    with pytest.raises(InvalidStateTransitionException) as exc_info:
        state.validate_transition("DONE", ["DONE", "IN_PROGRESS"])

    assert exc_info.value.details["current_status"] == "IN_PROGRESS"
    assert exc_info.value.details["target_status"] == "DONE"
    assert "1" in exc_info.value.details["reason"]
    assert "incomplete" in exc_info.value.details["reason"]


@pytest.mark.parametrize("child_statuses", [[], ["DONE"], ["DONE", "DONE"]])
def test_done_transition_accepts_complete_or_no_children(child_statuses):
    state = WorkflowStateFactory.get_state("IN_PROGRESS")

    state.validate_transition("DONE", child_statuses)


@pytest.mark.parametrize("status_name", ["UNKNOWN", "", "CANCELLED"])
def test_unknown_workflow_status_is_rejected(status_name):
    with pytest.raises(InvalidStateTransitionException) as exc_info:
        WorkflowStateFactory.get_state(status_name)

    assert exc_info.value.details["current_status"] == status_name
    assert exc_info.value.details["target_status"] == "UNKNOWN"
    assert "not a recognized workflow state" in exc_info.value.details["reason"]
