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

    exc = InvalidStateTransitionException("REVIEW", "TO_DO", "not allowed")

    assert exc.details == {
        "current_status": "REVIEW",
        "target_status": "TO_DO",
        "reason": "not allowed",
    }


def test_sprint_backlog_and_permission_failures_are_domain_exceptions():
    from app.core.exceptions import (
        BacklogOrderConflictException,
        PermissionDeniedException,
        ScrumDomainException,
        SprintStateConflictException,
    )

    sprint_exc = SprintStateConflictException("sprint-1", "already active")
    backlog_exc = BacklogOrderConflictException("duplicate position")
    permission_exc = PermissionDeniedException("user-1", "SCRUM_MASTER", "start sprint")

    assert isinstance(sprint_exc, ScrumDomainException)
    assert sprint_exc.details == {"sprint_id": "sprint-1"}
    assert isinstance(backlog_exc, ScrumDomainException)
    assert isinstance(permission_exc, ScrumDomainException)
    assert permission_exc.details == {
        "user_id": "user-1",
        "required_role": "SCRUM_MASTER",
        "action": "start sprint",
    }
