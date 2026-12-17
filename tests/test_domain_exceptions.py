def test_scrum_domain_exception_preserves_message_and_details():
    from app.core.exceptions import ScrumDomainException

    exc = ScrumDomainException("domain failure", {"field": "title"})

    assert exc.message == "domain failure"
    assert exc.details == {"field": "title"}


def test_scrum_domain_exception_defaults_details_to_empty_dict():
    from app.core.exceptions import ScrumDomainException

    exc = ScrumDomainException("domain failure")

    assert exc.message == "domain failure"
    assert exc.details == {}


def test_work_item_not_found_describes_missing_item():
    from app.core.exceptions import WorkItemNotFoundException

    exc = WorkItemNotFoundException("item-123")

    assert exc.details == {"work_item_id": "item-123"}
    assert "item-123" in exc.message


def test_invalid_state_transition_describes_statuses_and_reason():
    from app.core.exceptions import InvalidStateTransitionException

    exc = InvalidStateTransitionException(
        "REVIEW",
        "TO_DO",
        "transition not allowed",
    )

    assert exc.details == {
        "current_status": "REVIEW",
        "target_status": "TO_DO",
        "reason": "transition not allowed",
    }
    assert "REVIEW" in exc.message
    assert "TO_DO" in exc.message
    assert "transition not allowed" in exc.message


def test_sprint_conflict_describes_sprint_and_message():
    from app.core.exceptions import SprintStateConflictException

    exc = SprintStateConflictException("sprint-123", "Sprint is already active.")

    assert exc.details == {"sprint_id": "sprint-123"}
    assert "sprint-123" in exc.message
    assert "Sprint is already active." in exc.message


def test_backlog_order_conflict_is_a_domain_exception():
    from app.core.exceptions import (
        BacklogOrderConflictException,
        ScrumDomainException,
    )

    exc = BacklogOrderConflictException("Duplicate backlog position.")

    assert isinstance(exc, ScrumDomainException)
    assert exc.details == {}
    assert exc.message == "Duplicate backlog position."


def test_permission_denied_describes_user_role_and_action():
    from app.core.exceptions import PermissionDeniedException

    exc = PermissionDeniedException("user-123", "SCRUM_MASTER", "start sprint")

    assert exc.details == {
        "user_id": "user-123",
        "required_role": "SCRUM_MASTER",
        "action": "start sprint",
    }
    assert "user-123" in exc.message
    assert "SCRUM_MASTER" in exc.message
    assert "start sprint" in exc.message
